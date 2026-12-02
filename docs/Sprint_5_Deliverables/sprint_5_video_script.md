# Sprint 5 Video Voiceover Script — Tankscii : Terminal Artillery

**Target File:** `sprint_5_video_walkthrough.mp4` (1080p @ 30fps, H.264/AAC)  
**Maximum Duration:** 10:00 (5:00 Network Explanation + 5:00 Gameplay Demonstration)  
**Narration:** Recorded in your own voice (no AI TTS)

---

## PART 1: Network Explanation & System Understanding (0:00 – 5:00)

### 1.1 1-Router, 3-Subnet CML Topology Layout (0:00 – 1:15)

**[SCREEN CUE: Show your CML Workbench topology diagram with `es-Client1`, `es-Client2`, `R1`, and `es-Server`.]**

> "Hi, I'm Ethan Sheffield, and this is my Sprint 5 walkthrough for **Tankscii : Terminal Artillery**, a multiplayer CLI artillery game built in Python 3 for CS 457.
>
> Looking at the CML topology, the network uses a **1-router, 3-subnet** design centered around a single Cisco IOS router, **R1**:
> - **Subnet A** (`192.168.10.0/24`) hosts **es-Client1** (`Player_1`), connected to `R1` interface `Gi0/1` (`192.168.10.1`).
> - **Subnet B** (`192.168.11.0/24`) hosts **es-Client2** (`Player_2`), connected to `R1` interface `Gi0/2` (`192.168.11.1`).
> - **Subnet C** (`192.168.20.0/24`) hosts our authoritative game server node, **es-Server**, with a static IP of `192.168.20.100`, connected to `R1` interface `Gi0/3` (`192.168.20.1`)."

---

### 1.2 Step-by-Step Packet Traversal (1:15 – 2:15)

**[SCREEN CUE: Trace the path from `es-Client1` -> `R1 Gi0/1` -> `R1 Gi0/3` -> `es-Server` and back.]**

> "When **es-Client1** sends game traffic to the server, packets follow a clean routed path:
> 1. **es-Client1** (`192.168.10.x`) sees that `192.168.20.100` is on a remote subnet, so it sends the IP packet to its default gateway, **R1** on `Gi0/1` (`192.168.10.1`).
> 2. **Router R1** inspects the destination IP, performs a routing lookup across its directly connected interfaces, and forwards the packet out `Gi0/3` (`192.168.20.1`) onto Subnet C.
> 3. **es-Server** receives the packet at `192.168.20.100` on TCP port `8080`.
> 4. All server responses—such as `STATE_UPDATE` broadcasts to both players—follow the exact symmetrical path back through `R1` out `Gi0/1` to Client 1 and `Gi0/2` to Client 2."

---

### 1.3 Node Responsibilities & Cisco Services (2:15 – 3:00)

**[SCREEN CUE: Briefly highlight `R1` config or topology labels for DHCP/DNS, Clients, and Server.]**

> "Each node in the lab has a distinct role:
> - **Router R1** acts as the **Default Gateway** for all three subnets, a **multi-pool DHCP server** dynamically assigning IPv4 leases and DNS settings to Subnet A and Subnet B, and the **Authoritative DNS server** resolving `server.sheffield.edu` to `192.168.20.100`.
> - **es-Client1** and **es-Client2** run `client.py` as `Player_1` and `Player_2`, resolving the server via DNS and rendering the `80x24` ASCII battlefield.
> - **es-Server** runs `server.py`, binding `0.0.0.0:8080` and maintaining the single authoritative source of truth for game state, physics, and turn timers."

---

### 1.4 Protocol & Wireshark Deep-Dive (3:00 – 4:00)

**[SCREEN CUE: Open Wireshark showing `udp.port == 53` (and DHCP DORA if captured), then TCP stream / JSON frames.]**

> "In Wireshark, when a client launches with `-i server.sheffield.edu -p 8080`, we first see **DNS resolution** over **UDP port 53**: the client queries `R1` for the `A` record of `server.sheffield.edu`, and `R1` replies with `192.168.20.100` (alongside the DHCP DORA leases obtained when the Alpine nodes booted).
>
> Immediately after DNS, the client completes a **TCP 3-way handshake** with `192.168.20.100:8080`. Over that TCP stream, Tankscii uses **newline-delimited UTF-8 JSON framing** (`\n`). Every message has a 4-key envelope—`msg_type`, `player_id`, `timestamp`, and `payload`—covering `CONNECT`, `LOBBY_WAIT`, `GAME_START`, `MOVE`, `FIRE`, `STATE_UPDATE`, `STATE_RESUME`, `ERROR`, `DISCONNECT`, and `GAME_OVER`."

---

### 1.5 Degraded Traffic Trace Analysis (4:00 – 5:00)

**[SCREEN CUE: Show CML Link Condition on `Gi0/3` (100–250ms latency, 20ms jitter, 5–10% packet loss), then open `sprint_5_degraded_network.pcap` in Wireshark and apply the three filters.]**

> "To test transport resilience, I applied CML link impairments on `R1` interface `Gi0/3`—configuring **100 to 250 milliseconds of latency**, **20 milliseconds of jitter**, and **5 to 10 percent packet loss**—and captured `sprint_5_degraded_network.pcap` during active gameplay.
>
> Filtering Wireshark for:
> 1. **`tcp.analysis.retransmission`**: Here we can see TCP segments being re-sent by the sender when game payloads or ACKs were dropped by the impaired link.
> 2. **`tcp.analysis.duplicate_ack`**: When packet loss creates a sequence-number gap, the receiver sends duplicate ACKs for the last contiguous byte received, signaling out-of-order delivery.
> 3. **Delta-time timestamps**: Looking at the packet delta times during `STATE_UPDATE` exchanges, we can directly observe the 100ms+ round-trip delays introduced by the link condition—while the game's `bytearray` stream accumulator cleanly reassembles every JSON frame without crashing or corrupting state."

---

## PART 2: Gameplay & Application Demonstration (5:00 – 10:00)

### 2.1 Server & Dual-Client Startup (5:00 – 6:00)

**[SCREEN CUE: Arrange 3 terminals side-by-side (`es-Server`, `es-Client1`, `es-Client2`).]**

> "Now let's switch to the live gameplay demonstration on the CML nodes.
>
> First, on **es-Server**, I'll start the authoritative server with `python3 server.py -p 8080`. It binds to `0.0.0.0:8080` using a single-threaded `selectors.DefaultSelector` event loop and enters `WAITING_FOR_PLAYERS`.
>
> Next, on **es-Client1**, I'll run `python3 client.py -i server.sheffield.edu -p 8080` and enter a nickname. It resolves `server.sheffield.edu` via `R1` DNS, sends `CONNECT`, and receives `LOBBY_WAIT` as `Player_1`.
>
> Now on **es-Client2**, I'll run `python3 client.py -i server.sheffield.edu -p 8080`. Once both players connect, the server transitions to `GAME_START`, generates a random battlefield map—here we got one of the non-flat presets—and broadcasts `GAME_START` to both clients."

---

### 2.2 Live Gameplay & Turn Enforcement (6:00 – 7:30)

**[SCREEN CUE: Play 1–2 full rounds showing `MOVE`, invalid/out-of-turn or validation if desired, `FIRE`, animated arc, cratering, and HP update.]**

> "Let's play through a couple of turns. On `Player_1`'s turn, I can optionally `MOVE` once—say `MOVE RIGHT 3`—which the server validates against `move_used` and board bounds before broadcasting `STATE_UPDATE (action="MOVE")` to both screens.
>
> Now I'll fire with `FIRE 45 75`. The server simulates the ballistic trajectory against the `80x24` terrain, applies crater deformation and damage (`25 HP` direct hit, `10 HP` shrapnel), and broadcasts `STATE_UPDATE (action="FIRE")`. Both clients animate the projectile arc in place, update the cratered terrain, and refresh the round and HP scoreboard before handing the turn to `Player_2`.
>
> Notice how all of this is multiplexed on one server thread using `selectors.DefaultSelector`—no per-client threads or mutex locks needed."

---

### 2.3 Abrupt Disconnect Simulation (7:30 – 8:15)

**[SCREEN CUE: Press `Ctrl+C` (or close terminal) on `es-Client1` mid-match. Show `es-Server` logs and `es-Client2` terminal.]**

> "Now let's test **stateful disconnect and reconnect recovery**. Mid-match, I'll abruptly kill **es-Client1** with `Ctrl+C` (simulating a dropped connection or closed terminal).
>
> Look at **es-Server**: instead of crashing or deleting the match, it catches the `ConnectionResetError` / `0-byte EOF`, unregisters only the dropped socket, and marks `Player_1` as `TEMPORARILY_DISCONNECTED`."

---

### 2.4 State Preservation & 60s Grace Timer (8:15 – 9:00)

**[SCREEN CUE: Point to `es-Server` log showing the 60s grace period and `es-Client2` immediately displaying the disconnect notice.]**

> "In the server logs, you can see the **60-second reconnection grace timer** running while the server holds the entire game state in memory—the terrain, craters, tank positions, HP scores, current round, and active turn.
>
> At the same time, **es-Client2** immediately receives `STATE_UPDATE (action="PLAYER_DISCONNECTED")` without hanging on input, notifying them that `Player_1` disconnected and the match is paused."

---

### 2.5 Seamless Stateful Reconnection (9:00 – 10:00)

**[SCREEN CUE: On `es-Client1`, re-run `python3 client.py -i server.sheffield.edu -p 8080` and enter the same nickname. Show `STATE_RESUME` on both clients and take one more turn.]**

> "Within the 60-second window, I'll re-launch **es-Client1** using `python3 client.py -i server.sheffield.edu -p 8080` and enter the same player nickname.
>
> The server matches the returning nickname to `Player_1`'s active `ClientSession`, re-attaches the new socket, restores the turn deadline, and sends `STATE_RESUME` to **both** clients.
>
> As you can see on both terminals, the exact board terrain, craters, HP scores, round number, and turn order are restored seamlessly without losing any match progress. I can fire another shot right away and continue the game.
>
> That concludes the Sprint 5 network and gameplay walkthrough. Thanks for watching!"
