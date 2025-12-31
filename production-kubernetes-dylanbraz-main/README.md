[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/-WpVV78p)
# Lab 4: Deploying Kubernetes to the Cloud

<p align="center">
    <!--FAST API-->
        <img src="https://user-images.githubusercontent.com/1393562/190876570-16dff98d-ccea-4a57-86ef-a161539074d6.svg" width=10% alt="FastAPI">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--REDIS LOGO-->
        <img src="https://user-images.githubusercontent.com/1393562/190876644-501591b7-809b-469f-b039-bb1a287ed36f.svg" width=10% alt="Redis">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--KUBERNETES-->
        <img src="https://user-images.githubusercontent.com/1393562/190876683-9c9d4f44-b9b2-46f0-a631-308e5a079847.svg" width=10% alt="Kubernetess">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--Azure-->
        <img src="https://user-images.githubusercontent.com/1393562/192114198-ac03d0ef-7fb7-4c12-aba6-2ee37fc2dcc8.svg" width=10% alt="Azure">
</p>

- [Lab 4: Deploying Kubernetes to the Cloud](#lab-4-deploying-kubernetes-to-the-cloud)
  - [Lab Overview](#lab-overview)
  - [Lab Setup](#lab-setup)
  - [Lab Objectives](#lab-objectives)
    - [Deployment Requirements](#deployment-requirements)
    - [Documentation Requirements](#documentation-requirements)
  - [Submission](#submission)
  - [Grading](#grading)
  - [Time Expectations](#time-expectations)
  - [Helpful Tips](#helpful-tips)
    - [How to approach this lab](#how-to-approach-this-lab)
    - [Understanding the Cloud Landscape](#understanding-the-cloud-landscape)
    - [Useful Commands](#useful-commands)
      - [Hitting `/bulk-predict` API endpoint](#hitting-bulk-predict-api-endpoint)
      - [Using non-`latest` tags for production deployment](#using-non-latest-tags-for-production-deployment)
      - [Generate and apply kustomize files](#generate-and-apply-kustomize-files)
      - [Various `Istio`/`Cert-Manager`/`External-DNS` lookups](#various-istiocert-managerexternal-dns-lookups)
      - [Miscellaneous commands](#miscellaneous-commands)
    - [Developing on Apple Silicon](#developing-on-apple-silicon)
  - [Understanding Kustomize](#understanding-kustomize)
  - [Reviewing in Azure Portal](#reviewing-in-azure-portal)

## Lab Overview

The goal of `lab_4` is to deploy your application to an online cloud provider as well as:

- Use [Kustomize](https://kustomize.io/) to enable a consistent approch to deploying between `Minikube` and `Azure Kubernetes Service (AKS)`
- Properly tag your aplication image with best practice in mind.
- Push your API image to `Azure Container Registry (ACR)` to enable deploying your application in a secure way to a production cluster
- Deploy your application to `AKS` using `istio` and `kustomize`
  - In your local environment you __will not__ use  `istio` (this is why we use `kustomize`)

Additionally the following have been handled for you automatically:

- DNS (`{namespace}.mids255.com` using `external-dns`)
- TLS Cert (Let's encrypt certs generated using `cert-manager`)
- HTTP -> HTTPS redirection `istio-gateway`
- Istio Gateway for DNS `istio-gateway`

No changes to your FastAPI/past application will be required for this lab, this is solely about deploying your application to the cloud.

## Lab Setup

- [x] Copy your code from lab 3 into a new lab folder `lab_4`. You will use the same model you trained in `lab_4`
- [ ] Install [Azure CLI](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli) (sometimes referred to as `az`) on your local machine
- [ ] Install [Azure Kubelogin](https://azure.github.io/kubelogin/install.html) on your machine
- [ ] Setup your Azure Account
  - You should have received an email to your berkeley email account inviting you
  - If you do not have access, please notify an instructor in the appropriate Slack channel.
- [ ] Utilize the following commands to setup your local system to work with our Azure account
  - [ ] Authenticate to Azure with your `@berkeley.edu`
    - `az login --tenant berkeleydatasciw255.onmicrosoft.com`
  - [ ] Set Subscription to the one for the class
    - `az account set --subscription=${SUBSCRIPTION_ID}`
    - Subscription ID: `0257ef73-2cbf-424a-af32-f3d41524e705`
  - [ ] Authenticate to the `AKS` cluster
    - `az aks get-credentials --name w255-aks --resource-group w255 --overwrite-existing`
  - [ ] Change your kubernetes context between the `AKS` cluster and `minikube`
    - `kubectl config use-context minikube`
    - `kubectl config use-context w255-aks`
  - [ ] Login to `ACR` repository
    - `az acr login --name w255mids`
- [ ] Get your kubernetes namespace prefix, referred to as `$NAMESPACE` or `$IMAGE_PREFIX`
  - DNS Normalized form of your `@berkeley.edu` email address, DNS does not allow for `_` or `.`
  - Change `_` to `-` and remove all `.`
    - `winegarj@berkeley.edu` -> `winegarj`
    - `test_123.4@berkeley.edu` -> `test-1234`
- [ ] Modify the provided `submission-namespace.yaml` file so that the `my-namespace` key has its value set to your namespace which you deployed your resources to.

> [!Caution]
> We will use the `submission-namespace.yaml` file to run the autograder against your deployment in Azure. Modifying this value to anything other than your own is considered academic dishonesty and will result in an automatic 0% on the assignment.

## Lab Objectives

### Deployment Requirements

- [ ] Review the supplied `.k8s` directory in your `lab_4` folder
  - [ ] Modify to work within your namespace
    - You will change your namespace from `w255` which you were deploying to locally to the normalized form of your `@berkeley.edu`
- [ ] Modify the provided files in `.k8s` directory to allow for local development

> [!TIP]
> You should not be modifying any of the files in the `base` folder, you should only be modifying the files in the `overlays` folder. You will need to make at least some modification to each file in the prod overlay.

- [ ] Review the stubs for production and make any changes required
  - A `VirtualService` will be required for `AKS`
  - Review [this documentation from istio about how a Virtual Service works](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
- [ ] Push your image to a namespaced location in `ACR`
  - The name for your image should be `lab4`
  - The tag for your image should be the "short" hash of the last commit you have made before pushing your image
    - Example: `w255mids.azurecr.io/winegarj/lab4:ae2e838`
    - It is good practice to commit your code before building the image. Using the short git hash as the tag, you can then cross reference your built image to the code that you have committed in your repo.
    - You can build this as a bash script:
      1. Get the short commit hash from the git CLI
      1. Save that value into a variable
      1. Build your docker image
      1. Tag your image
      1. Push your image to the registry
  - [Check out this documentation from Microsoft on pushing images to ACR](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-get-started-docker-cli?tabs=azure-cli#create-an-alias-of-the-image)
- [ ] Deploy your application in `AKS`
- [ ] Be able to get a prediction from your API in `AKS`
  - You will automatically be able to access your API at `$NAMESPACE.mids255.com/lab/{predict,health,bulk-predict}` if you configured everything appropriatly.
  - This is based on the `VirtualService` defined.

> [!TIP]
> We recommend writing a bash script that does the process of building, pushing, and deploying your project as this will enable you to be more efficient with your time.

### Documentation Requirements

- [ ] Create a `README.md` for how to deploy your application
- [ ] An example curl request we can use to test against the `$NAMESPACE.mids255.com/lab/predict` and `$NAMESPACE.mids255.com/lab/bulk-predict` endpoints that meets your request model in your API
- [ ] Answer the questions in `SHORT-ANSWER.md`

## Submission

All code will be graded off your deployment in Azure.

## Grading

Grades will be given based on the following:

|       __Criteria__        |             __0%__             |                            __50%__                            |                               __90%__                               |                              __100%__                               |
|:------------------------: |:-----------------------------: |:------------------------------------------------------------: |:------------------------------------------------------------------: |:------------------------------------------------------------------: |
|         _Functional API_  | No Endpoints Work              | Some Endpoints Functional                                     | Most Endpoints Functional                                           | All Criteria Met                                                    |
|  _Kubernetes Deployment_  | Deployment not in Cloud        | Deployments exist but lack key functionality                  | Kubernetes deployment mostly functional                             | All Criteria Met                                                    |
|           _Docker Image_  | No Docker Image pushed to ACR  | Docker Image uses latest tag only                             | Docker Image uses hardcoded tag                                     | Docker Image uses correct tag and is automated                      |
|          _Documentation_  | No Documentation exists        | Very weak documentation                                       | Documentation missing some elements                                 | All Criteria Met                                                    |
| _Short-Answer Questions_  | No Questions Attempted         | Minimal or incorrect answers                                  | Mostly well thought through answers but may be missing some points  | Clear and succinct answers that demonstrate understanding of topic  |

## Time Expectations

This lab will take approximately ~10-20 hours. Most of the time will be spent configuring `kustomize` and reviewing the `istio` processes.

---

## Helpful Tips

### How to approach this lab

We have done our best to organize this lab in a top-down fashion to best direct your order of operations.

### Understanding the Cloud Landscape

Consider the following visualization of the different azure services and how the commands described in [Lab Setup](#lab-setup).

```mermaid
flowchart TB
subgraph Userland [ ]
User(User)
Developer(Developer)
end
    subgraph Az [Azure]
        subgraph Subs [Subscription]
            subgraph RG [Resource Group]
                subgraph ACR [Azure Container Registery]
                    subgraph repo [Container Repo]
                        i1(image tag:4f925d7)
                        i2(image tag:29a727c):::fa
                    end
                end
                subgraph k8s [Azure Kubernetes Service]
                    subgraph subgraph_padding1 [ ]
                        subgraph cn [Namespace: your-name-here]
                            direction TB
                            subgraph subgraph_padding2 [ ]
                            NPS2(ClusterIP: lab-prediction-service):::nodes
                            subgraph PD [Python Deployment]
                                direction TB
                                IC1(Init Container: verify-redis-dns)
                                IC2(Init Container: verify-redis-ready)
                                FA(Fast API Container):::fa

                                IC1 --> IC2 --> FA
                            end
                            NPS1(ClusterIP: redis-service):::nodes
                            RD(Redis Deployment)

                            NPS1 <-->|Port 6379| PD
                            NPS1 <-->|Port 6379| RD
                            NPS2 <-->|Port 8000| PD

                        end
                    end
                end
                i2 -.- FA
            end
        end
    end
end

User <----> NPS2

Developer -.->|az login| Az
Developer -.->|az account set| Subs
Developer -.->|az acr login| ACR
Developer -.->|az aks get-credentials| k8s
Developer -->|docker push| repo

classDef nodes fill:#68A063
classDef subgraph_padding fill:none,stroke:none
classDef inits fill:#cc9ef0
classDef fa fill:#00b485

style cn fill:#B6D0E2;
style RD fill:#e6584e;
style PD fill:#FFD43B;
style k8s fill:#b77af4;
style Az fill:#00aaff;
style Subs fill:#ffbf14;
style RG fill:#9debff;
style ACR fill:#cccccc;
style repo fill:#e7e7e7;
style Userland fill:#ffffff,stroke:none;

class subgraph_padding1,subgraph_padding2 subgraph_padding
class IC1,IC2 inits

```

### Useful Commands

#### Hitting `/bulk-predict` API endpoint

```bash
NAMESPACE=winegarj
curl -X 'POST' "https://${NAMESPACE}.mids255.com/lab/bulk-predict" -L -H 'Content-Type: application/json' -d '{"houses": [{ "MedInc": 8.3252, "HouseAge": 42, "AveRooms": 6.98, "AveBedrms": 1.02, "Population": 322, "AveOccup": 2.55, "Latitude": 37.88, "Longitude": -122.23 }]}'
```

#### Using non-`latest` tags for production deployment

Consider the following bash code-snippet for your `build-push.sh` script. examine each line and see if you can make sense of what we are doing.

```bash
# The export is important so that is available to a subcommand such as the one called by yq
export TAG=$(some way to generate hash/strings)
yq -i '.images[].newTag = env(TAG)' .k8s/overlays/prod/kustomization.yaml
```

#### Generate and apply kustomize files

```bash
kubectl kustomize .k8s/overlays/dev
kubectl apply -k .k8s/overlays/dev
```

#### Various `Istio`/`Cert-Manager`/`External-DNS` lookups

```bash
kubectl --namespace externaldns logs -l "app.kubernetes.io/name=external-dns,app.kubernetes.io/instance=external-dns"
kubectl --namespace istio-ingress get certificates ${NAMESPACE}-cert
kubectl --namespace istio-ingress get certificaterequests
kubectl --namespace istio-ingress get gateways ${NAMESPACE}-gateway
```

#### Miscellaneous commands

```bash
# Image prefix is a DNS-compliant version of your berkeley email address
# DNS does not allow for _ or .
# Change _ to - and remove all . if you want to manually write IMAGE_PREFIX
# Example: winegarj@berkeley.edu -> winegarj
# Example: test_123.4@berkeley.edu -> test-1234
# IMAGE_PREFIX=winegarj
IMAGE_PREFIX=$(az account list --all | jq '.[].user.name' | grep -i berkeley.edu | awk -F@ '{print $1}' | tr -d '"' | tr -d "." | tr '[:upper:]' '[:lower:]' | tr '_' '-' | uniq)

# FQDN = Fully-Qualified Domain Name
IMAGE_NAME=lab4
ACR_DOMAIN=w255mids.azurecr.io
IMAGE_FQDN="${ACR_DOMAIN}/${IMAGE_PREFIX}/${IMAGE_NAME}"

az acr login --name w255mids

docker tag ${IMAGE_NAME} ${IMAGE_FQDN}
docker push ${IMAGE_FQDN}
docker pull ${IMAGE_FQDN}
```

### Developing on Apple Silicon

Even though we are building our codebase as docker images, it is important that the images align in their underlying architecture of the machine it will be running on. Images that are built _on_ an Apple Silicon device will have their CPU architecture designed _for_ Apple Silicon. The kubernetes cluster that we are using in Azure _is not_ Apple Silicon architecture. __This means that you will run into issues running your natively built images unless you specify the correct architecture if you are building on a different architecture than what you are deploying on.__ To remedy this, you must specify the architecture in the build command:

```bash
docker build --platform linux/amd64 -t ${IMAGE_NAME}:${TAG} .
```

As noted previously, you may want to consider creating a build-push script which will simplify your life so that it will automatically apply these features to your process (hint: this could be integrated into some automatic CI/CD build pipeline in your future work)

## Understanding Kustomize

`Kustomize` is a tool designed to simplify the process of deploying your application to different environemnts (ex. development, local, production, QA, etc.).
It allows you to create a `base` set of Kubernetes YAML files and then customize them for different environments using a declarative approach.

You use `kustomize` by applying `overlays` to patch over portions of your `base` YAMLs.

`Kustomize` is so useful that it is natively built into `kubectl` through the argument of `kubectl -k`

Check out [this documentation for more details about how to use kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/).

Here is a review that might be useful when trying to understand how `kustomize` works. We do not recommend installing `kustomize` as they outline since `kustomize` is included within `kubectl`. <https://www.densify.com/kubernetes-tools/kustomize/>

## Reviewing in Azure Portal

You can login to Azure with your Berkeley email and connect to the DATASCI 255 tenant. This will enable you to look at various objects in the cluster and in the cloud.

Below is a link to the class cluster in the Azure Portal:

- <https://portal.azure.com/#@berkeleydatasciw255.onmicrosoft.com/resource/subscriptions/0257ef73-2cbf-424a-af32-f3d41524e705/resourceGroups/w255/providers/Microsoft.ContainerService/managedClusters/w255-aks/overview>
