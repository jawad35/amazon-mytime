"""
Mock integrations for AWS SageMaker, SNS, and Weights & Biases (W&B).
These stubs let the demo run offline but can be extended with real SDKs.
"""

import random
import time

# --- SageMaker Stub ---
def call_sagemaker_endpoint(employee_id, features):
    """
    Pretend to call SageMaker for anomaly detection.
    Returns a mock anomaly score and reason.
    """
    time.sleep(0.3)  # simulate network latency
    score = round(random.uniform(0.1, 0.95), 2)
    reason = "Normal Punch" if score < 0.6 else "Late Punch Detected"
    return {"employee_id": employee_id, "score": score, "reason": reason}


# --- SNS Stub ---
def publish_sns_notification(message, topic_arn="arn:aws:sns:us-east-1:123456789:demo-topic"):
    """
    Pretend to publish an SNS notification.
    """
    print(f"[SNS MOCK] Topic: {topic_arn}, Message: {message}")
    return {"status": "success", "message": message}


# --- W&B Stub ---
def log_to_wandb(metrics, project="amazon_tna_demo"):
    """
    Pretend to log metrics to Weights & Biases.
    """
    print(f"[W&B MOCK] Project: {project}, Metrics: {metrics}")
    return {"status": "success", "metrics": metrics}
