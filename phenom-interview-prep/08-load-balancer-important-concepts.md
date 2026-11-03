# Load Balancer: Important Interview Concepts

## 1. What is a load balancer?

A load balancer receives client requests and distributes them across multiple application instances.

```text
                ┌→ FastAPI instance 1
Client → LB ────┼→ FastAPI instance 2
                └→ FastAPI instance 3
```

It provides one public address while the application instances remain private.

## 2. Why do we use it?

- Distributes traffic across instances.
- Prevents one instance from handling everything.
- Stops sending traffic to unhealthy instances.
- Allows instances to be added when traffic grows.
- Keeps the application available when one instance fails.
- Supports rolling deployments with less downtime.
- Can handle HTTPS and SSL certificates.

## 3. How does it know which instances are working?

Each FastAPI instance exposes a health endpoint:

```python
@app.get("/health")
def health():
    return {"status": "healthy"}
```

The load balancer calls this endpoint regularly.

```text
Instance 1 → Healthy   → Receives traffic
Instance 2 → Healthy   → Receives traffic
Instance 3 → Unhealthy → No traffic
```

When instance 3 becomes healthy again, it can be added back automatically.

## 4. Common traffic-distribution methods

- **Round robin:** Send each request to the next instance.
- **Least connections:** Select the instance with fewer active requests.
- **Weighted routing:** More powerful instances receive more traffic.
- **IP hash:** Requests from the same client normally reach the same instance.

For stateless FastAPI services, round robin or least connections is usually enough.

## 5. Can we skip Nginx when we have a load balancer?

Yes, if the load balancer already provides everything the application needs.

```text
Client → Cloud Load Balancer → FastAPI instances
```

A managed cloud load balancer can commonly handle:

- HTTPS and SSL certificates
- Health checks
- Traffic distribution
- Path-based routing
- Request limits and timeouts
- Web Application Firewall integration

In this design, Nginx is optional.

## 6. Can we use both a load balancer and Nginx?

Yes.

```text
Client → Cloud Load Balancer → Nginx → FastAPI
```

Use both when Nginx has an application-specific responsibility, such as:

- Serving static files
- Custom proxy rules
- Response compression
- Special headers
- Detailed connection or buffering settings
- Routing that the cloud load balancer cannot easily provide

Do not add Nginx only because it is common. Every additional layer adds configuration, monitoring and failure points.

## 7. Load balancer only vs load balancer with Nginx

| Load balancer only | Load balancer with Nginx |
|---|---|
| Simpler architecture | More control over proxy behavior |
| Fewer components to maintain | Can serve static files directly |
| Cloud provider manages the entry layer | Supports custom routing and headers |
| Good for most API services | Useful for special requirements |

Good interview answer:

> If the cloud load balancer already handles HTTPS, health checks and routing, I can send requests directly to FastAPI and skip Nginx. I would keep Nginx only when I need its custom proxy, static-file, compression or connection-handling features.

## 8. Is Kubernetes mandatory?

No. A load balancer does not require Kubernetes.

### Without Kubernetes

```text
Client
  ↓
Cloud Load Balancer
  ↓
Auto Scaling Group / Container Service
  ↓
FastAPI instances
```

Examples include:

- Virtual machines with an auto-scaling group
- AWS ECS or Fargate
- Azure Container Apps
- Google Cloud Run
- Other managed container platforms

### With Kubernetes

```text
Client
  ↓
Cloud Load Balancer
  ↓
Kubernetes Ingress / Service
  ↓
FastAPI Pods
```

Kubernetes is useful when we need to manage many services, containers, deployments and scaling rules. It is not necessary for a simple application.

## 9. Does the cloud provider handle everything?

The cloud provider manages the load-balancer infrastructure, but we must configure how it should behave.

We normally configure:

- Public domain and listener ports such as `443`
- SSL certificate
- Backend target group
- Health-check path such as `/health`
- Routing rules
- Network and security rules
- Timeouts
- Logging and monitoring
- Auto-scaling rules

The cloud provider runs and maintains the load-balancer servers. It does not automatically understand our application's requirements.

Also, the load balancer does not create FastAPI instances by itself. An auto-scaling group, container service or Kubernetes normally manages the instances.

## 10. High-level cloud architecture

```text
Internet
   |
   v
DNS: api.example.com
   |
   v
Managed Load Balancer
  - HTTPS certificate
  - Routing rules
  - Health checks
   |
   v
Backend target group
   |
   +--------------------+--------------------+
   |                    |                    |
   v                    v                    v
FastAPI 1           FastAPI 2           FastAPI 3
Private network     Private network     Private network
   |                    |                    |
   +--------------------+--------------------+
                        |
                        v
                 Database / Redis
```

The FastAPI instances should not be publicly accessible. Only the load balancer should be allowed to reach their application port.

## 11. High-level configuration flow

### Step 1: Run the application

- Run multiple stateless FastAPI instances.
- Store shared data in a database or Redis, not instance memory.

### Step 2: Create a target group

- Register the FastAPI instances or container service.
- Configure the application port, for example `8000`.

### Step 3: Configure health checks

- Path: `/health`
- Healthy response: HTTP `200`
- Unhealthy instances are removed from traffic.

### Step 4: Configure the listener

- Listen on HTTPS port `443`.
- Attach the SSL certificate.
- Forward requests to the target group.

### Step 5: Configure networking

- Internet can access only the load balancer.
- Only the load balancer can access the FastAPI port.
- Database access is limited to the application instances.

### Step 6: Configure scaling and monitoring

- Add instances when CPU, requests or response time increases.
- Remove extra instances when traffic decreases.
- Monitor healthy instance count, latency and error rate.

## 12. Important production points

### Keep FastAPI stateless

Any request may reach any instance. Store sessions and shared state in a common store.

### Configure timeouts

The client, load balancer and application timeouts should be planned together. Long operations should generally run in background workers.

### Use graceful shutdown

During deployment:

1. Stop sending new requests to the old instance.
2. Allow its current requests to finish.
3. Shut it down after the grace period.

### Do not retry unsafe writes blindly

Retries of `POST` or update requests can create duplicates. Use an idempotency key when such requests may be retried.

## 13. What should we monitor?

- Healthy and unhealthy instance count
- Requests per second
- Response time
- `4xx` and `5xx` responses
- Rejected or timed-out connections
- CPU and memory of application instances
- Number of running instances

## 14. Interview answer

> A load balancer provides one entry point and distributes requests across healthy FastAPI instances. It performs health checks and removes failed instances from traffic. Kubernetes is not mandatory; the instances can be managed using virtual machines, an auto-scaling group or a managed container service. A cloud load balancer can handle HTTPS, routing and health checks, so Nginx can be skipped. I would keep Nginx only if I need custom proxy rules, static-file serving, compression or special connection handling. The application instances remain stateless and private, while scaling and monitoring track the number and health of instances.

## Memory points

Remember: **Receive → Check → Distribute → Scale**

- **Receive:** One public entry point receives traffic.
- **Check:** Health checks find working instances.
- **Distribute:** Requests go only to healthy instances.
- **Scale:** Instance manager adds or removes capacity.

