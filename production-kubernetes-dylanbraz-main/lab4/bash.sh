#!/bin/bash

# Variables
NAMESPACE="dylanbrazier"  # Replace with your namespace
IMAGE_NAME="lab4"
ACR_NAME="w255mids.azurecr.io"
COMMIT_HASH=$(git rev-parse --short HEAD)  # Get the short Git commit hash
IMAGE_TAG="${ACR_NAME}/${NAMESPACE}/${IMAGE_NAME}:${COMMIT_HASH}"

# Log into Azure ACR
echo "Logging into Azure ACR..."
az acr login --name w255mids || { echo "ACR login failed"; exit 10; }

# Build Docker image
echo "Building Docker image..."
docker build -t "${IMAGE_TAG}" . || { echo "Docker build failed"; exit 10; }

# Push Docker image to ACR
echo "Pushing Docker image to ACR..."
docker push "${IMAGE_TAG}" || { echo "Docker push failed"; exit 10; }

# Output success
echo "Docker image pushed successfully!"
echo "Image: ${IMAGE_TAG}"

# Deploy to AKS
echo "Deploying to AKS..."
kubectl apply -k ./k8s/overlays/prod || { echo "Deployment failed"; exit 10; }

# Verify the deployment
echo "Deployment completed. Verifying..."
kubectl get pods -n "${NAMESPACE}"
kubectl get svc -n "${NAMESPACE}"

echo "Deployment successful! Access your API at:"
echo "https://${NAMESPACE}.mids255.com/lab/{predict,health,bulk-predict}"
