# Architecture Overview

This demo simulates an Amazon-scale Time & Attendance (TnA) system integrating ML models, notifications, and reporting.

```mermaid
graph TD
  A[Employee Punch] --> B[EventBridge]
  B --> C[Lambda Validation]
  C --> D[SageMaker Model]
  D --> E[DynamoDB Attendance DB]
  D --> F[SNS Notifications]
  E --> G[Manager Console]
  G --> H[S3 Reports]
  G --> I[Audit Logs]
