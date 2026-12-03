**Study Pack – TCP vs. UDP (CN301)**  

---

## 1. Concise Summary  

- **TCP (Transmission Control Protocol)** – a **connection‑oriented** protocol.  
  - Guarantees that data arrives **reliably** and **in the order sent**.  
  - Establishes a connection with a **3‑way handshake** before any data is transferred.  

- **UDP (User Datagram Protocol)** – a **connectionless** protocol.  
  - Does **not guarantee reliability** or ordering of packets.  
  - Has very **low overhead**, making it useful for **real‑time video streaming** where speed matters more than perfect accuracy.  

---

## 2. Key Terms & Definitions  

| Term | Definition (based on lecture notes) |
|------|--------------------------------------|
| **TCP** | A connection‑oriented, reliable, and ordered transport protocol that uses a 3‑way handshake to set up a connection. |
| **UDP** | A connectionless, unreliable, low‑overhead transport protocol, often used for real‑time video streaming. |
| **Connection‑oriented** | A communication style where a session is established before data is sent (e.g., TCP). |
| **Connectionless** | A communication style where data is sent without first establishing a session (e.g., UDP). |
| **Reliable** | Guarantees that data reaches its destination without loss (TCP provides this). |
| **Unreliable** | No guarantee that data will arrive; lost packets are not retransmitted (UDP provides this). |
| **Ordered delivery** | Data arrives in the same sequence it was sent (TCP ensures this). |
| **Low‑overhead** | Minimal extra information or processing required for transmission (characteristic of UDP). |
| **3‑way handshake** | The three‑step process TCP uses to establish a connection before data transfer. |
| **Real‑time video streaming** | Delivery of video content where speed is critical and occasional loss is acceptable; UDP is commonly used. |

---

## 3. Practice Questions  

1. **Multiple Choice (Easy)**  
   Which protocol uses a 3‑way handshake?  
   a) UDP  
   b) TCP  
   c) Both UDP and TCP  
   d) Neither  

2. **True/False (Easy)**  
   UDP guarantees that packets are received in the order they were sent.  

3. **Short Answer (Medium)**  
   List two characteristics that make UDP suitable for real‑time video streaming.  

4. **Comparison (Medium)**  
   Explain one key difference between TCP and UDP regarding reliability.  

5. **Scenario (Hard)**  
   A video‑chat application needs to minimize latency even if a few video frames are lost. Which transport protocol should it choose and why, based on the lecture notes?  

---

## 4. Answer Key with Explanations  

1. **Answer:** b) TCP  
   **Explanation:** The lecture notes state that TCP “uses 3‑way handshake,” while UDP does not.  

2. **Answer:** False  
   **Explanation:** UDP is described as “unreliable” and does not guarantee ordered delivery.  

3. **Answer:**  
   - **Low‑overhead:** UDP adds minimal extra data, keeping transmission fast.  
   - **Unreliable (loss‑tolerant):** Because occasional packet loss is acceptable in real‑time video, UDP’s lack of reliability does not hinder performance.  
   **Explanation:** The notes link UDP’s low overhead and unreliability to its suitability for real‑time video streaming.  

4. **Answer:** TCP is **reliable** (it ensures data arrives), whereas UDP is **unreliable** (it does not guarantee delivery).  
   **Explanation:** The notes explicitly label TCP as “reliable” and UDP as “unreliable.”  

5. **Answer:** The application should use **UDP**.  
   **Explanation:** The lecture notes say UDP is “connectionless, unreliable, and low‑overhead, suitable for real‑time video streaming.” Minimizing latency (low overhead) and tolerating some loss (unreliable) match the requirements of a video‑chat app.  

---  

*End of Study Pack*