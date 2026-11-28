# 2. Essential Docker Commands

## Commands worth remembering

### 1. Build an image

```bash
docker build -t my-api:1.0 .
```

- `build`: creates an image from the Dockerfile.
- `-t my-api:1.0`: gives the image a name and version.
- `.`: uses the Dockerfile and files in the current folder.

```text
Dockerfile + application code -> image
```

### 2. Run a container

```bash
docker run -d --name my-api-container -p 8000:8000 my-api:1.0
```

- `run`: creates and starts a new container.
- `-d`: runs it in the background. (-d means detach mode. so that you can use terminal again)
- `--name`: gives the container a readable name.
- `-p 8000:8000`: maps `laptop port : container port`.
- `my-api:1.0`: is the image to run.

Open `http://localhost:8000` to access the application.

To pass local environment variables:

```bash
docker run -d --env-file .env --name my-api-container -p 8000:8000 my-api:1.0
```

Do not copy `.env` into the image or commit it to Git.

#### Create now and start later

```bash
docker create --name my-api-container my-api:1.0
docker start my-api-container
```

- `docker create` creates a stopped container from an image.
- `docker start` starts that container.

```text
image name or ID -> docker create -> container name or ID -> docker start
```


### 3. Check containers

```bash
docker ps
```

Shows running containers.

```bash
docker ps -a
```

Shows running and stopped containers.

### 4. Read logs

```bash
docker logs my-api-container
```

Follow new logs continuously:

```bash
docker logs -f my-api-container
```

Show only the latest 100 lines:

```bash
docker logs --tail 100 my-api-container
```

Press `Ctrl + C` to stop following logs. The container keeps running.

### 5. Open a shell inside a running container

```bash
docker exec -it my-api-container sh
```

- `exec`: runs a command inside a running container.
- `-it`: lets you interact with the terminal.
- `sh`: opens a shell.

Some images include Bash:

```bash
docker exec -it my-api-container bash
```

Use this to inspect files, environment variables, or network problems. Do not manually change application code inside a production container.

### 6. Stop and remove a container

```bash
docker stop my-api-container
docker rm my-api-container
```

`stop` stops the application. `rm` removes the stopped container but does not delete its image.

## Quick command meanings

You should recognize these in an interview, but you do not need to memorize all of them immediately.

| Command | Simple meaning |
|---|---|
| `docker --version` | Show the installed Docker version. |
| `docker login` | Sign in to Docker Hub or another registry. |
| `docker pull nginx:alpine` | Download an image. |
| `docker inspect my-api-container` | Show detailed image or container information. |
| `docker images` | List downloaded images. Same as `docker image ls`. |
| `docker create my-api:1.0` | Create a container without starting it. |
| `docker start my-api-container` | Start an existing stopped container. |
| `docker run my-api:1.0` | Create and start a new container. |
| `docker ps` | List running containers. |
| `docker ps -a` | List running and stopped containers. |
| `docker exec my-api-container command` | Run a command inside a running container. |
| `docker stop my-api-container` | Stop a container safely. |
| `docker kill my-api-container` | Stop a container immediately. |
| `docker rm my-api-container` | Remove a stopped container. |
| `docker rmi my-api:1.0` | Remove an image. |
| `docker history my-api:1.0` | Show an image's layers. |
| `docker restart my-api-container` | Restart a container. |
| `docker stats` | Show container CPU and memory usage. |
| `docker cp my-api-container:/app/log.txt .` | Copy a file from a container. |
| `docker volume ls` | List Docker volumes. |
| `docker network ls` | List Docker networks. |

## Check an image's history

```bash
docker history my-api:1.0
```

This shows how the image was built, including its layers, commands, and the size added by each layer.

Use it to:

- find which build step made an image large;
- understand the image's layers;

## Docker Compose commands

Use Compose when the application has multiple services such as frontend, backend, Redis, or a database.

```bash
docker compose up -d --build
```

Builds images and starts all services in the background.

```bash
docker compose ps
docker compose logs -f backend
docker compose down
```

- `ps`: checks the services.
- `logs`: follows logs for one service.
- `down`: stops and removes the Compose containers and network.

## Simple troubleshooting flow

When a container is not working:

```text
1. docker ps -a                  -> Is it running or stopped?
2. docker logs my-api-container -> What error occurred?
3. docker inspect ...           -> Are ports and settings correct?
4. docker exec -it ... sh       -> Check inside the running container.
5. docker stats                 -> Is it using too much CPU or memory?
```

## Important differences

### `EXPOSE` and `-p`

- `EXPOSE 8000` documents the container's intended port.
- `-p 8000:8000` makes that port reachable from your laptop.

## Possible interview questions

### 2. What happens when you run `docker run`?

 `docker run` means `docker create + docker start`.

### 3. What does `-p 8000:8000` mean?

It maps port `8000` on the host to port `8000` inside the container. The format is `host:container`.

### 4. Why does a container stop immediately?

A container runs only while its main process is running. It stops when that process finishes or crashes. Check `docker logs` for the cause.

### 5. How do you debug a failing container?

Check `docker ps -a`, read `docker logs`, inspect its configuration, and use `docker exec` if the container is still running.

### 6. What is the difference between `CMD` and `docker exec`?

`CMD` defines the default process started with the container. `docker exec` runs an additional command inside an already running container.

### 7. Does `EXPOSE` publish a port?

No. It documents the port. Use `-p` or a Compose `ports` entry to publish it.

### 8. How do containers keep data after they are removed?

Store persistent data in a Docker volume or an external database. Data kept only inside the container can be lost when it is removed.

### 9. Why use Docker Compose?

Compose defines and runs multiple related services from one YAML file, including their ports, settings, networks, and volumes.

### 10. What is the difference between `docker stop` and `docker kill`?

`stop` gives the application time to shut down safely. `kill` stops it immediately and should normally be a last resort.

### 11. Why should images use version tags?

Tags such as `my-api:1.0.0` make deployments repeatable and allow a quick rollback to an older working image.

### 12. What does `docker history` show?

It shows an image's layers, the commands that created them, and the size of each layer. It is useful for understanding and reducing image size.

### 13. Which commands should you remember first?

```text
docker build
docker run
docker create
docker start
docker ps
docker logs
docker exec
docker history
docker stop
docker rm
docker compose up/down
```
