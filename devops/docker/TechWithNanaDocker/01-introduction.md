# Docker Introduction

## What is a container?

Running instance of docker image.

<img src="images/docker-image-layers.png" alt="Docker image layers showing a Linux base image and application layers" width="700">

## How containers help development

- **Isolated environment:** each application runs with its own dependencies without affecting other applications.
- **Packaged setup:** the image contains the application, runtime, and required packages. Configuration is provided when the container starts.
- **Simple startup:** one command can download and run the application.
- Run same app with 2 different versions. we can do this also.

```bash
docker run image-name
```

Developers do not need to manually install every dependency on their computer.

## Where are images stored?

Docker images are stored in an online container registry.

- **Public registry:** public images are available to everyone. Example: Docker Hub.
- **Private registry:** images are available only to authorized users or companies. Examples: private Docker Hub repositories and AWS ECR.

## Simple definitions

- **Image:** packaged application.
- **Container:** running instance of an image.
- **Registry:** service that stores and shares images.
- **Repository:** collection of versions of one image inside a registry.

## Why are image layers useful?

A PostgreSQL image contains multiple layers.

```bash
docker pull postgres
```

- The first download may take longer because none of its layers are available on your machine or server.
- When you download a newer version, Docker reuses the layers that are already available and have not changed.
- Docker downloads only the new or changed layers.

This makes image downloads and builds faster and avoids downloading the same data again.
