# Kafka — Simple Interview Notes

Based on the [TechWorld with Nana Kafka tutorial](https://www.youtube.com/watch?v=QkdkLdMBuL0).

## 1. Problem without Kafka

Imagine an Order service directly calling Payment, Inventory, Notification and Analytics services.

Problems:

- Services become tightly connected.
- Adding a new service requires changing existing code.
- One slow or failed service can affect the complete request.
- Handling large traffic becomes difficult.

## 3. Main terms

![Producer, topic and consumers](./assets/kafka-video/producer-topic-consumers.png)

### Event

Information describing something that happened.

```text
“Order 101 was created”
```

An event normally contains an event type and related data.

### Producer

The application that sends an event to Kafka.

```text
Order Service → publishes order.created
```

### Topic

A named place where related events are stored.

```text
order-events topic
  ├── order.created
  ├── order.updated
  └── order.cancelled
```

Think of a topic as a folder and events as files inside it.

### Consumer

An application that subscribes to a topic and processes its events.

```text
Notification Consumer → sends confirmation
Inventory Consumer    → reduces stock
Payment Consumer      → creates invoice
```

### Broker

One Kafka server that receives and stores events.

### Kafka cluster

Multiple Kafka brokers working together.

```text
Broker 1 + Broker 2 + Broker 3 = Kafka cluster
```

Using multiple brokers provides more storage, better performance and fault tolerance.

## 4. Complete event flow

```text
1. Customer places an order
2. Order Service becomes the producer
3. It publishes an order.created event
4. Kafka stores it in the order-events topic
5. Subscribed consumers read the event
6. Each consumer performs its own work
```

The producer and consumers do not need to know about each other's implementation.

## 5. Is Kafka a database?

No.

- A database stores the application's current data.
- Kafka stores a stream of events for a configured retention period.
- Consumers can read or replay those events.

Example:

```text
Database → Current order status is SHIPPED

Kafka → order.created
        order.paid
        order.shipped
```

Kafka supports application communication and event history. It does not normally replace the main database.

## 6. Why divide a topic into partitions?

A busy topic may receive millions of events. One consumer cannot process everything quickly.

Kafka divides the topic into partitions.

![A topic divided into partitions for scaling](./assets/kafka-video/partitions.png)

```text
order-events topic
  ├── Partition 0 → Consumer 1
  ├── Partition 1 → Consumer 2
  └── Partition 2 → Consumer 3
```

Benefits:

- Events can be processed in parallel.
- More consumers can share the work.
- Partitions can be stored across different brokers.
- Kafka can handle more reads and writes.

Kafka maintains event order inside one partition, not across the complete topic.

## 7. Consumer groups

A consumer group is a team of consumers sharing the work.

![Consumers sharing topic partitions](./assets/kafka-video/consumer-group.png)

```text
Inventory consumer group
  ├── Consumer 1 reads Partition 0
  ├── Consumer 2 reads Partition 1
  └── Consumer 3 reads Partition 2
```

Important rules:

- One partition goes to one consumer in a group at a time.
- If there are three partitions, up to three consumers can work in parallel.
- An extra consumer stays idle.
- Kafka redistributes partitions if a consumer fails. This is called **rebalancing**.

Different consumer groups can read the same events independently.

```text
order-events
  ├── Inventory consumer group
  ├── Notification consumer group
  └── Analytics consumer group
```

## 8. Normal consumer vs stream processing

### Normal consumer

Processes events individually.

```text
order.created → Send confirmation email
```

### Kafka Streams

Continuously processes many events for calculations or transformations.

Examples:

- Live sales total
- Website activity tracking
- Low-stock calculation
- Real-time recommendations

## 9. Kafka vs a traditional message broker

The video uses this comparison:

- **Traditional broker:** Like live television. A message is generally processed and removed.
- **Kafka:** Like a streaming platform. Events remain for a period, so consumers can read at their own speed or replay them.

Kafka is useful when event retention, replay and high-volume streaming are important.

## 10. Replication and failure handling

Kafka can copy a partition to multiple brokers.

```text
Partition 0
  ├── Leader on Broker 1
  └── Replica on Broker 2
```

- Producers and consumers use the leader.
- The replica keeps a copy.
- If the leader fails, an available replica can become the new leader.

This helps Kafka continue working when a broker fails.

## 11. ZooKeeper and KRaft

Kafka needs to know:

- Which brokers are active
- Where partitions are stored
- Which replica is the leader

Older Kafka clusters used **ZooKeeper** for this coordination.

Modern Kafka uses **KRaft**, which performs this coordination inside Kafka and removes the ZooKeeper dependency.

For an interview, remember only:

```text
Old Kafka → ZooKeeper
Modern Kafka → KRaft
```

## 12. Most common interview questions

### Why use Kafka?

To separate services, process events asynchronously, handle high traffic and allow replay.

### Does Kafka replace a database?

No. The database stores current application data; Kafka stores event streams for a retention period.

### Why are topics divided into partitions?

To distribute storage and process events in parallel.

### Does Kafka guarantee order?

Yes, but only inside one partition.

### What is a consumer group?

A group of consumers sharing a topic's partitions.

### What happens when a consumer fails?

Kafka assigns its partitions to another consumer in the group.

### What happens when a broker fails?

If replicas are configured, another replica can become the leader.

## 13. Interview answer

> Kafka is an event-streaming platform used as a middle layer between services. A producer publishes an event to a topic, and subscribed consumers process it independently. Topics are divided into partitions for parallel processing and scaling. Consumers in the same group share those partitions. Kafka retains events, so consumers can process them at their own speed or replay them. A Kafka cluster contains multiple brokers, and partition replication helps the system continue when a broker fails.

## Memory flow

```text
Producer → Topic → Partitions → Consumer Group
                         stored on Brokers
```

Video frames in this note are from the linked TechWorld with Nana tutorial and are included only as study references.

