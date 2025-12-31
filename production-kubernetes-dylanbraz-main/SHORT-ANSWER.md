# Short Answer Questions

## What are the downsides of using `latest` as your docker image tag?

The latest tag does not guarantee a specific version of the image, making it unclear which version is being used (different versions being deployed across environments or over time). Docker caches the latest image locally, and updates to the latest tag may not be pulled unless explicitly forced.

## What does `kustomize` do for us?

Allows you to customize Kubernetes configurations without modifying the original resource files. It is natively supported by kubectl, making it easy to integrate with existing workflows.
