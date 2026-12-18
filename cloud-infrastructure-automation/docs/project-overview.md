# Project Overview

## Title
**End-to-End Cloud Infrastructure Deployment, Monitoring and Automated Incident Recovery Using AWS, Docker, Kubernetes, Prometheus and Grafana**

## Problem Statement
Modern cloud engineering teams must not only deploy applications reliably, but also monitor infrastructure and application telemetry in real time, route actionable alerts, detect anomalies early, and recover rapidly from common operational failures without manual guesswork.

## Objectives
1. Deliver a containerized Python Flask web service with built-in health, readiness, version, info, and Prometheus `/metrics` endpoints.
2. Provide a local-first Docker Compose observability stack (Prometheus, Grafana, Alertmanager, Node Exporter).
3. Support Kubernetes orchestration (Minikube locally, optional AWS EKS) with self-healing probes, ReplicaSets, ResourceQuotas, NetworkPolicies, and HPA.
4. Design reproducible, least-privilege AWS infrastructure (VPC, EC2, Security Groups, IAM, ECR) using Terraform and step-by-step documentation.
5. Implement safe Python and Bash automation for health checks, threshold-based incident detection, diagnostic reporting, and bounded recovery.
6. Automate validation, unit testing, image building, and optional ECR/EKS delivery through GitHub Actions.

## Documented Version Selections
| Component | Version | Rationale |
| --- | --- | --- |
| Python | `3.11` (`python:3.11-slim-bookworm`) | Long-term stability, small footprint, modern typing & performance |
| Flask | `3.0.3` | Stable WSGI microframework |
| Gunicorn | `22.0.0` | Production-grade WSGI HTTP server |
| Prometheus | `v2.53.1` (LTS) | Long-Term Support release with stable PromQL & Alerting |
| Grafana | `11.1.0` | Modern provisioning, time-series & stat panels |
| Alertmanager | `v0.27.0` | Stable grouping, inhibition, and routing |
| Node Exporter | `v1.8.2` | Standard Linux kernel/host metrics exporter |
| kube-state-metrics | `v2.13.0` | Kubernetes Pod/Deployment state metrics |
| Terraform | `>= 1.5.0` (AWS provider `~> 5.50`) | Declarative, reproducible AWS IaC |
