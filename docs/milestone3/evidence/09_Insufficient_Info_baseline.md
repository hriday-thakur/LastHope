**Study Pack – CS401 Distributed Systems (CAP Theorem)**  

---

## 1. Concise Summary  
The **CAP theorem** tells us that a distributed data store cannot guarantee all three of the following at the same time:

1. **Consistency** – every read sees the same data.  
2. **Availability** – every request gets a response (success or failure) quickly.  
3. **Partition Tolerance** – the system keeps working even when network links between nodes fail (i.e., the network is “partitioned”).

Because real networks can experience partitions, a system must choose to favor **either Consistency or Availability** when a partition occurs.  

---

## 2. Key Terms & Definitions  

| Term | Definition (as given in the lecture) |
|------|--------------------------------------|
| **CAP theorem** | A principle stating that a distributed store cannot simultaneously guarantee **Consistency**, **Availability**, and **Partition Tolerance**. |
| **Consistency** | All nodes see the same data at the same time; a read returns the most recent write. |
| **Availability** | Every request to the system receives a response (either success or failure) without waiting indefinitely. |
| **Partition Tolerance** | The system continues to operate despite network partitions (loss of communication between some nodes). |

---

## 3. Practice Questions (mixed difficulty)

1. **Recall** – List the three properties involved in the CAP theorem.  
2. **Understanding** – Explain in one sentence why a distributed system cannot guarantee all three CAP properties at once.  
3. **Application** – If a network partition occurs, a system must sacrifice either Consistency or Availability. Give one example of what “sacrificing Consistency” might look like.  
4. **Analysis** – Which two CAP properties can a system reliably provide when there is **no** network partition? Briefly justify your answer.  
5. **Critical Thinking** – Imagine you are designing a distributed database for a banking application where correct balances are critical. Which two CAP properties would you prioritize, and why?

---

## 4. Answer Key with Explanations  

1. **Answer:** Consistency, Availability, Partition Tolerance.  
   **Explanation:** These are the three components named in the CAP theorem.

2. **Answer:** Because a network partition can break communication, the system must choose between giving every client a response (Availability) or ensuring all responses reflect the same up‑to‑date data (Consistency).  
   **Explanation:** The theorem proves that during a partition you cannot simultaneously guarantee both a correct, uniform view of data and that every request is answered.

3. **Answer:** Sacrificing Consistency could mean the system returns stale or out‑of‑date data to some clients while still responding to all requests.  
   **Explanation:** The system stays available, but the data seen by different nodes may diverge until the partition heals.

4. **Answer:** Consistency and Availability can both be provided when there is **no** partition.  
   **Explanation:** Without a partition, all nodes can communicate, so the system can keep data synchronized (Consistency) and answer every request promptly (Availability). Partition Tolerance is only relevant when a partition actually occurs.

5. **Answer:** Prioritize **Consistency** and **Partition Tolerance** (or Consistency and Availability, depending on the design). A typical banking system would choose Consistency and Partition Tolerance, accepting that during a network split some operations may be delayed or rejected to keep balances correct.  
   **Explanation:** Financial correctness is more important than always responding instantly; it is better to refuse a transaction than to allow an incorrect balance. Partition Tolerance is needed because network failures can happen, so the system must still protect data integrity even when parts of the network are isolated.  

---  

*All information above is drawn directly from the provided lecture slide on the CAP theorem.*