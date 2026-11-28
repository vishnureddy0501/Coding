# 1. Docker Fundamentals

## What is docker?
   Containerization tool

## Why Docker?

Applications need specific language versions, packages, and settings. Differences between laptops and servers can cause the familiar problem: **"It works on my machine."**

Before containers, teams commonly used virtual machines.
A virtual machine is like creating a separate computer inside your existing computer.
it  has it's own OS and uses a portion of the physical computer's resources, such as CPU, RAM, and storage.

Docker provides a lighter way to package and run applications.

Docker containers are:

- smaller than VMs;
- faster to start;
- easy to create and replace;
- consistent across development, testing, and production.

Docker does not completely replace VMs. Containers often run inside VMs in cloud environments.

## Dockerfile

Instructions for building an image.

## Image

A packaged application with its code and dependencies.

### Image layers

An image is built from small, read-only parts called **layers**. Each main Dockerfile instruction creates a layer.

```text
Python base       -> layer 1
Install packages -> layer 2
Copy code        -> layer 3
```

Docker saves completed layers in its build cache. During the next build, it reuses layers that have not changed.

```text
Packages unchanged -> reuse layers 1 and 2
Code changed        -> rebuild only layer 3
```

If a layer changes, Docker rebuilds that layer and every layer after it. Layers make builds and downloads faster and avoid storing the same files repeatedly.

## Container

A running instance of an image.

One image can create many containers.

## Does a container have storage?

Yes. A container has a writable storage layer for files created or changed while it runs.

```text
Stop or restart container -> files remain
Remove container          -> files are lost
Create a new container    -> starts with fresh storage
```

## Where should data be stored?

Keep only temporary data inside the application container.

- Database records -> MongoDB Atlas, AWS RDS, or another database.
- Uploaded files -> AWS S3 or similar object storage.
- Cache -> Redis.

Write application logs to standard output. Keep passwords and API keys in environment variables or a secret manager.

## Docker volume

Docker Volume stores Data. It is outside of container. 
the container can be replaced/removed/stoped, but its data remains.

For example, PostgreSQL saves records on disk. A volume keeps those records safe outside its container.

```text
PostgreSQL container -> Docker volume -> saved records remain
```

Docker Volume is useful when you self-host a database in Docker (for persistent data storage).
Managed services such as MongoDB Atlas, AWS RDS, and S3 already manage persistence, so the application container usually don't need volume.

## Registry

An online place that stores images, such as Docker Hub or AWS ECR.

```text
Developer uploads image -> Registry -> Server downloads image
```

## Remember

- Dockerfile = instructions for creating an image.
- Image = packaged application.
- Image layers = reusable, read-only parts of an image.
- Container = running instance of an image.
- Container storage = temporary and tied to that container.
- Volume = persistent disk for stateful services running in Docker.
- Registry = place that stores images.
