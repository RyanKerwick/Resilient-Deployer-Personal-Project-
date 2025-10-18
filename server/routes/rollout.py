# Policy and automation
from flask import Blueprint, request, jsonify
import requests
from typing import Dict, Any

from ..models import Release, Deployment, DeploymentStatus

def strip_json_from_raw(raw_data: str) -> Dict[str, str]:
    # Handle pseudo-JSON manually
    # Remove braces and split on commas
    cleaned = raw_data.strip("{} \r\n")
    parts = [p.strip() for p in cleaned.split(",") if p.strip()]
    data = {}
    for part in parts:
        if ":" in part:
            k, v = part.split(":", 1)
            data[k.strip()] = v.strip()
    return data

def create_rollout_blueprint(deps: Dict[str, Any]) -> Blueprint:
    bp = Blueprint("rollout", __name__)
    SessionLocal = deps["SessionLocal"]
    AGENT_BASE_URL = deps["AGENT_BASE_URL"].rstrip('/')
    
    def call_agent_apply(artifact_path: str) -> bool:
        url = f"{AGENT_BASE_URL}/apply"
        
        payload = {"artifact_path": artifact_path}
        
        resp = requests.post(url, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()
    
    @bp.post("/__echo")
    def __echo():
        import json
        
        raw_data = request.get_data(as_text=True)
        data = strip_json_from_raw(raw_data)
        
        service = data.get("service")
        version = data.get("version")
        artifact_path = data.get("artifact_path")
        
        return jsonify({
            "service": service,
            "version": version,
            "artifact_path": artifact_path
        })
        
    
    @bp.post("/releases")
    def create_release():
        
        """Summary
            Release registration - validates input and creates a Release row in the db.
        Returns:
            id: id of release
            service: targeted service
            version: version being released
            artifact_path: points to agent running service
        """
        # Read and validate input
        raw = request.get_data(as_text=True)
        data = strip_json_from_raw(raw)
        service = data.get("service")
        version = data.get("version")
        artifact_path = data.get("artifact_path")
        if not all([service, version, artifact_path]):
            return jsonify({"error": "service, version, and artifact_path are required"}), 400
        
        # Open db session
        session = SessionLocal()
        try:
            # Create the release row
            rel = Release(service=service, version=version, artifact_path=artifact_path)
            session.add(rel)
            session.commit()
            session.refresh(rel)
            return jsonify({
                "id": rel.id,
                "service": rel.service,
                "version": rel.version,
                "artifact_path": rel.artifact_path
            }), 201
        finally:
            session.close()
            
            
    @bp.post("/deploy")
    def deploy():
        
        """_summary_
            Deployment registration - validates input, creates a Deployment row in the db, sends deployment to agent,
            and evaluates agent response
        Returns:
            id: id of deployment
            status: Agent's response status
            release_id: Intended version being deployed
            error: Text of error or None if ran successfully
        """
        
        # Read and validate input
        data = request.get_json()
        release_id = data.get("release_id")
        if not release_id:
            return jsonify({"error": "release_id is required"}), 400
        
        # Open db session
        session = SessionLocal()
        try:
            rel = session.get(Release, release_id)
            if not rel:
                return jsonify({"error": f"release {release_id} not found"}), 404
            
            # Create the deployment row
            dep = Deployment(release_id = rel.id, status=DeploymentStatus.QUEUED)
            session.add(dep)
            session.commit()
            session.refresh(dep)
            
            # Mark deployment as running
            dep.status = DeploymentStatus.RUNNING
            session.commit()
            
            # Call the agent
            try:
                agent_result = call_agent_apply(rel.artifact_path)
                
                status = str(agent_result.get("status", ""))
                
                if status == "SUCCESS":
                    dep.status = DeploymentStatus.SUCCESS
                    dep.error = None
                else:
                    dep.status = DeploymentStatus.FAILURE
                    dep.error = agent_result.get("output")
            except requests.RequestException as e:
                dep.status = DeploymentStatus.FAILURE
                dep.error = f"Agent error: {e}"
                
            session.commit()
            
            return jsonify({
                "deployment_id": dep.id,
                "status": str(dep.status),
                "release_id": dep.release_id,
                "error": dep.error
            }), 200
            
        finally:
            session.close()
            
    @bp.get("/deploy/<int:deployment_id>")
    def get_deploy(deployment_id: int):
        
        """_summary_
            Get Deployment - Looks for deployment by id and returns deployment info or error if deployment not found
        Returns:
            error: Text of error or None
            deployment_id: ID of deployment
            status: status of deployment
            release_id: release ID of deployment
        """
        session = SessionLocal()
        try:
            dep = Deployment(id = deployment_id)
            if not dep:
                return jsonify({"error": f"deployment {deployment_id} not found"}), 404
            return jsonify({
                "deployment_id": dep.id,
                "status": str(dep.status),
                "release_id": dep.release_id,
                "error": dep.error
            }), 200
        finally:
            session.close()
            
    return bp