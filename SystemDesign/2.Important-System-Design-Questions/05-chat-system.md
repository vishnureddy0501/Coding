# 05 — Design a Chat System ★★★★★

## Requirements

- One-to-one and group messages.
- Online users receive messages instantly.
- Offline users see history later and may receive push notification.
- Preserve order inside a conversation.

## Architecture

```text
Client ⇄ WebSocket gateway
              ↓
        Chat service → message DB
              ↓
       Redis Pub/Sub or broker
              ↓
        Other WebSocket gateways
```

## Message write flow

```text
Sender → gateway → chat service
       → save message with conversation sequence
       → publish “message created”
       → recipient's gateway pushes over WebSocket
```

Store before delivering so offline users do not lose messages.

## Ordering

Give every message a sequence number per conversation:

```text
conversation 10: message 501 = sequence 1
conversation 10: message 502 = sequence 2
```

Client sorts/renders by sequence. Global ordering across every chat is unnecessary and expensive.

## Multiple gateways

User A may connect to gateway 1 and user B to gateway 5. Redis Pub/Sub or a broker tells gateway 5 that it must push the message to B.

## Check yourself

1. Why save before WebSocket delivery?
2. Why do gateways need a broker/Redis?
3. Where does ordering matter?

### Answers

1. Offline/disconnected recipients can retrieve history.
2. Sender and recipient may be connected to different servers.
3. Inside one conversation, not globally.
