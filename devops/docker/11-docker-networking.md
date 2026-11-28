# 11. Docker Networking

Docker networking allows containers to communicate with each other and with your computer.

## Port mapping

A container is not automatically available from your computer. Publish its port using `-p`:

```bash
docker run -p 8000:8000 my-api
```

```text
localhost:8000 -> container:8000
   host port        container port
```

The format is always `host:container`.

## Container-to-container communication

Containers on the same Docker network communicate using container or service names.

```text
Frontend -> http://backend:8000
Backend  -> postgres:5432
```

Docker finds the correct container from the name. You do not need to find its IP address.

## Important: `localhost`

Inside a container, `localhost` means that same container.

```text
Frontend container -> localhost = frontend container
Backend container  -> localhost = backend container
```

Therefore, the frontend container should call `http://backend:8000`, not `http://localhost:8000`.

## Docker Compose networking

Docker Compose automatically creates a network for the services in `compose.yaml`.

```yaml
services:
  backend:
    build: ./backend

  postgres:
    image: postgres:17
```

The backend can connect to PostgreSQL using `postgres:5432`.

Publish only the ports that users or your computer need. Communication between containers can stay inside the Docker network.

## Useful commands

```bash
docker network ls
docker network inspect network-name
```

- `network ls`: lists Docker networks.
- `network inspect`: shows the containers connected to a network.

Create a network manually:

```bash
docker network create app-network
```

Start a container on that network:

```bash
docker run --network app-network --name backend my-api
```

Compose normally handles these steps automatically.

## If containers cannot communicate

Check that:

1. Both containers are on the same network.
2. You are using the service name, not `localhost`.
3. You are using the container's internal port.
4. The destination application is running on the correct port.

## Remember

```text
Computer to container -> published port, such as localhost:8000
Container to container -> service name, such as backend:8000
Inside a container     -> localhost means that container itself
```
