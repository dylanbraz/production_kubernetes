# How to Deploy Your Application

## 1. Ensure Prerequisites:

 - Access to the Kubernetes cluster.
 - Docker image is built and pushed to the appropriate container registry (e.g., w255mids.azurecr.io/dylanbrazier/lab4:<tag>).
 - kubectl CLI configured with your Kubernetes context.

## 2. Apply Configuration Files:

 - Deploy the Redis service

```bash
kubectl apply -f deployment-redis.yaml -n dylanbrazier
kubectl apply -f redis-service.yaml -n dylanbrazier
```

 - Deploy the FastAPI application

```bash
kubectl apply -f deployment-pythonapi.yaml -n dylanbrazier
kubectl apply -f service-pythonapi.yaml -n dylanbrazier
```

## 3. Verify Deployment:

 - Check pod status:

```bash
kubectl get pods -n dylanbrazier
```

 - Confirm services are running:

```bash
kubectl get svc -n dylanbrazier
```

## 4. Testing API Endpoints: Use the provided curl commands (below) to test the /lab/predict and /lab/bulk-predict endpoints.


# Example curl Requests

## Test /lab/predict

```bash
curl -X POST https://$NAMESPACE.mids255.com/lab/predict \
-H "Content-Type: application/json" \
-d '{"MedInc": 8.5, "HouseAge": 25, "AveRooms": 6, "AveBedrms": 1.5, "Population": 1200, "AveOccup": 3.5, "Latitude": 37.5, "Longitude": -122.3}'
```

## Test /lab/bulk-predict

```bash
curl -X POST https://$NAMESPACE.mids255.com/lab/bulk-predict \
-H "Content-Type: application/json" \
-d '{"houses":[{"MedInc":8.0,"HouseAge":30,"AveRooms":6,"AveBedrms":1,"Population":1200,"AveOccup":3.5,"Latitude":37.76,"Longitude":-122.45},{"MedInc":5.0,"HouseAge":20,"AveRooms":4,"AveBedrms":1,"Population":1500,"AveOccup":2.5,"Latitude":37.77,"Longitude":-122.46}]}'
```
