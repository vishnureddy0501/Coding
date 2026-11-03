# FastAPI Deployment: Load Balancer, API Gateway, and Nginx

## 1. Simple architecture

```text
Client
  |
  v
API Gateway
  |
  v
Load Balancer
  |
  +------------------+------------------+
  |                  |                  |
  v                  v                  v
Nginx              Nginx              Nginx
  |                  |                  |
  v                  v                  v
FastAPI            FastAPI            FastAPI
Instance 1         Instance 2         Instance 3
  |                  |                  |
  +------------------+------------------+
                     |
                     v
              Database / Cache
```

This is a high-level design. In a smaller application, one component may perform more than one responsibility.

For example, Nginx can also act as a load balancer and reverse proxy.

---

## 2. Why do we need these components?

A single FastAPI instance has limitations:

- It can handle only a limited amount of traffic.
- It becomes a single point of failure.
- Directly exposing the application server is less secure.
- Authentication, rate limiting, and routing may get duplicated across services.
- Deployments can temporarily interrupt requests.

These components help us build a system that is:

- Scalable
- Available
- Secure
- Easy to monitor
- Easy to deploy

---

## 3. What is a load balancer?

A load balancer distributes requests across multiple FastAPI instances.

```text
Request 1 → FastAPI instance 1
Request 2 → FastAPI instance 2
Request 3 → FastAPI instance 3
```

### Why do we use it?

- Prevents one server from receiving all the traffic.
- Allows us to add more FastAPI instances when traffic increases.
- Sends requests only to healthy instances.
- Reduces downtime when one instance fails.
- Supports rolling or zero-downtime deployments.

### Health check

FastAPI can expose a health endpoint:

```python
@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

The load balancer calls this endpoint regularly.

```text
Healthy instance   → Receive traffic
Unhealthy instance → Stop sending traffic
```

### Common load-balancing methods

- **Round robin:** Send each request to the next server.
- **Least connections:** Select the server handling fewer active requests.
- **Weighted routing:** Send more traffic to servers with higher capacity.

### Important design point

FastAPI instances should be stateless.

Do not store user sessions or important data in the memory of one instance. Store shared data in:

- Database
- Redis
- Shared object storage

Otherwise, the next request may reach another instance and lose the previous state.

---

## 4. What is an API gateway?

An API gateway is the common entry point for clients calling multiple backend services.

```text
                       → User service
Client → API Gateway   → Deals service
                       → Notification service
```

### Main responsibilities

- Route requests to the correct service.
- Validate authentication tokens.
- Apply rate limits.
- Check API keys or client permissions.
- Collect common logs and metrics.
- Apply request-size limits.

### Example routing

```text
/api/users/*         → User service
/api/deals/*         → Deals service
/api/notifications/* → Notification service
```

### Why not implement everything in FastAPI?

FastAPI should still perform business-level authorization and validation.

The gateway handles common platform rules so every microservice does not implement the same code separately.

### Gateway vs load balancer

| API gateway | Load balancer |
|---|---|
| Routes based on API path or service | Distributes traffic among instances |
| Handles authentication and rate limits | Checks instance health |
| Understands API-level rules | Focuses mainly on traffic distribution |
| Common entry point for multiple services | Improves availability and scaling |

---

## 5. What is Nginx?

Nginx is commonly used as a reverse proxy in front of FastAPI.

A reverse proxy receives the client request and forwards it to the internal FastAPI application.

```text
Client → Nginx → FastAPI
```

The client does not directly access the FastAPI server.

### Why use Nginx with FastAPI?

#### 1. Handles HTTPS and SSL certificates

- HTTPS encrypts data between the browser and server.
- An SSL certificate proves that the website is trusted.
- Nginx handles this encryption and certificate work.
- It then forwards the request to FastAPI inside the private network.

```text
Browser -- secure HTTPS --> Nginx -- internal request --> FastAPI
```

This is what **terminates HTTPS** means: the secure HTTPS connection ends at Nginx.

#### 2. Protects FastAPI

- Users access Nginx instead of the FastAPI port directly.
- Nginx can reject very large requests or too many connections.
- This prevents unnecessary traffic from reaching FastAPI.

#### 3. Serves static files

Static files are files that do not require backend logic, such as images, CSS and JavaScript.

Nginx can return these files directly. FastAPI remains free to handle API and business logic.

#### 4. Compresses responses

- Smaller responses use less network data and reach the browser faster.
- The browser automatically decompresses them.

#### 5. Adds security headers

Security headers are instructions sent to the browser.

They can tell the browser to:

- Always use HTTPS.
- Block some unsafe scripts or content.
- Prevent the page from being embedded inside another website.

These headers provide an additional browser-security layer.

#### 6. Distributes traffic

Nginx can send requests to multiple FastAPI instances so that one instance does not handle all the traffic.

### Simple Nginx configuration

```nginx
upstream fastapi_servers {
    server fastapi_1:8000;
    server fastapi_2:8000;
}

server {
    listen 443 ssl;
    server_name api.example.com;

    location / {
        proxy_pass http://fastapi_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### What happens here?

1. Nginx receives the HTTPS request.
2. It forwards the request to one FastAPI instance.
3. It passes the original host, IP address, and protocol in headers.
4. FastAPI processes the request and returns the response through Nginx.

---

## 6. Nginx vs API gateway

There is some overlap, but their main focus is different.

| Nginx | API gateway |
|---|---|
| Reverse proxy and web server | API-management layer |
| HTTPS termination | Authentication and API policies |
| Static files and compression | Rate limits based on user or API plan |
| Basic routing and load balancing | Routing across many microservices |
| Connection handling | API keys, versions, analytics and quotas |

Nginx can provide basic gateway features. A dedicated API gateway is useful when the system has many services and complex API policies.

---

## 7. How to design it step by step

### Step 1: Run multiple FastAPI instances

- Package the application using Docker.
- Run multiple containers or service replicas.
- Keep every instance stateless.

### Step 2: Add health endpoints

- Liveness: Is the process running?
- Readiness: Can it safely receive traffic?

Do not report ready when an essential dependency is unavailable.

### Step 3: Add Nginx or a cloud load balancer

- Terminate HTTPS.
- Forward requests to healthy instances.
- Configure connection and request timeouts.
- Preserve forwarding headers.

### Step 4: Add an API gateway when required

Use it when there are multiple services or shared API policies:

- Authentication
- Rate limiting
- Service routing
- API versions
- Common logging

### Step 5: Protect dependencies

- Use database connection pooling.
- Add Redis only where caching or shared state is needed.
- Set timeouts for database and external-service calls.
- Use retries only for temporary failures.
- Use idempotency for retried write requests.

### Step 6: Add observability

Track:

- Request count
- Response time
- Error rate
- Active connections
- CPU and memory
- Health-check failures

Pass one request/correlation ID through the gateway, Nginx, FastAPI, and logs.

---

## 8. Example request flow

Consider this request:

```text
GET /api/deals?page=2
```

1. The client sends an HTTPS request.
2. The API gateway validates the token and rate limit.
3. The gateway routes `/api/deals` to the Deals service.
4. The load balancer selects a healthy Deals service instance.
5. Nginx forwards the request to FastAPI.
6. FastAPI validates query parameters and permissions.
7. FastAPI fetches the deals from the database.
8. The response returns through Nginx and the gateway.

---

## 9. Failure handling

### One FastAPI instance fails

- Health check fails.
- Load balancer removes that instance.
- Other healthy instances continue serving requests.

### Traffic suddenly increases

- Monitoring detects high load.
- Add more FastAPI instances using autoscaling.
- Load balancer distributes traffic to them.

### A request takes too long

- Configure timeouts at the gateway, Nginx, FastAPI dependencies, and client.
- Cancel unnecessary work where possible.
- Move genuinely long processing to a background queue.

### A write request is retried

- Use an idempotency key.
- Return the previous result instead of creating duplicate data.

---

## 10. Common interview follow-up questions

### Can Nginx itself be the load balancer?

Yes. Nginx can reverse proxy and load-balance traffic across multiple FastAPI instances.

### If Nginx can load balance, why use another load balancer?

We do **not always need both**.

#### Small or simple setup

```text
Client → Nginx → FastAPI instances
```

- Nginx handles HTTPS, reverse proxying and load balancing.
- This is enough for many small applications.

#### Large or cloud setup

```text
Client → Cloud Load Balancer → Nginx/FastAPI instances
```

A separate cloud load balancer is useful because:

- It is managed by the cloud provider.
- It can run across multiple servers or availability zones.
- It automatically discovers new application instances.
- It removes unhealthy instances using health checks.
- It continues working even if one Nginx server fails.

If we use only one Nginx server, that Nginx server can become a single point of failure.

### Where do we configure load balancing?

It is generally **not written inside FastAPI business code**.

The location depends on the deployment:

| Setup | Where it is configured |
|---|---|
| Nginx | `nginx.conf` or another Nginx configuration file |
| Kubernetes | Deployment and Service YAML files |
| AWS/Azure/GCP | Cloud load-balancer configuration or infrastructure code |
| Docker Compose | Compose file defines instances; Nginx routes to them |

Example in Nginx:

```nginx
upstream fastapi_servers {
    server fastapi_1:8000;
    server fastapi_2:8000;
    server fastapi_3:8000;
}
```

The `upstream` block contains the FastAPI instances that can receive requests.

### How do we know how many instances are active?

The deployment platform manages and reports the instances.

- **Docker:** `docker ps` shows running containers.
- **Kubernetes:** `kubectl get pods` shows running, ready and failed pods.
- **Cloud platform:** Its console or monitoring service shows healthy instances.
- **Nginx:** Logs or a monitoring dashboard show requests and upstream failures.

In production, monitoring tools display:

- Desired number of instances
- Running instances
- Ready and healthy instances
- Failed or restarting instances
- CPU, memory, request count and response time

### How is an instance marked healthy?

1. Every FastAPI instance exposes a health endpoint such as `/health`.
2. The load balancer calls it regularly.
3. A successful response means the instance can receive traffic.
4. Repeated failures cause the instance to be removed from traffic.
5. When it becomes healthy again, it can receive traffic again.

```text
Three instances configured
        |
        +-- Instance 1: healthy   → receives traffic
        +-- Instance 2: healthy   → receives traffic
        +-- Instance 3: unhealthy → no traffic
```

### Important interview point

> FastAPI only provides the application and health endpoint. Nginx, Kubernetes or the cloud platform performs load balancing and tracks the running instances. We view the instance count and health through the deployment platform and monitoring dashboards.

### Do we always need all three?

No.

- Small application: Nginx → FastAPI
- Scaled single service: Load balancer → FastAPI instances
- Multiple microservices: API gateway → load balancers/services

Choose components based on actual requirements.

### Why not expose Uvicorn directly?

Uvicorn runs the FastAPI application, but a production entry layer provides HTTPS, safer connection handling, request limits, routing, and health-based traffic distribution.

### Where should authentication happen?

- Gateway: validate common token and reject invalid requests early.
- FastAPI service: verify business permissions and resource access.

### Is the load balancer a single point of failure?

It can be if only one instance is used. In production, use a managed load balancer or multiple redundant load balancer instances.

---

## 11. Interview answer

> In a production FastAPI system, I would run multiple stateless FastAPI instances. A load balancer distributes traffic and removes unhealthy instances. Nginx can act as a reverse proxy, terminate HTTPS, apply connection limits, and forward requests to FastAPI. If the application has multiple microservices, I would use an API gateway as the common entry point for routing, token validation, rate limiting, and common logging. Shared state would remain in the database or Redis, not inside a FastAPI instance. I would also add health checks, timeouts, metrics, correlation IDs, and idempotency for retried write requests.

## Memory points

Remember: **Gateway → Balance → Proxy → Process**

- **API gateway:** Common API rules and service routing
- **Load balancer:** Distribute traffic to healthy instances
- **Nginx:** HTTPS and reverse proxy
- **FastAPI:** Validation and business logic
- **Database/Redis:** Shared persistent state

