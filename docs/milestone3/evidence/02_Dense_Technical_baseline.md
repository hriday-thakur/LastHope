**CS301 – Pipelining Study Pack**  
*(Based only on the provided lecture notes)*  

---

## 1. Concise Summary  

- **5‑stage RISC pipeline**: The classic pipeline is divided into five sequential stages:  
  1. **IF** – Instruction Fetch  
  2. **ID** – Instruction Decode / Register fetch  
  3. **EX** – Execute / ALU operation  
  4. **MEM** – Memory access  
  5. **WB** – Write‑back to the register file  

- **Structural hazards**: Occur when two (or more) pipeline stages need the same hardware resource at the same time, causing a conflict.

- **Data hazards**: Arise from dependencies between instructions that are close together in the pipeline. Three types are:  
  - **RAW (Read‑After‑Write)** – a later instruction reads a register before an earlier instruction has written its result.  
  - **WAR (Write‑After‑Read)** – a later instruction writes a register before an earlier instruction has read it.  
  - **WAW (Write‑After‑Write)** – two instructions write the same register in the wrong order.  

- **Forwarding (also called bypassing)**: A hardware technique that supplies the needed result directly from a later pipeline stage to an earlier one, eliminating most RAW hazards without stalling the pipeline.

---

## 2. Key Terms & Definitions  

| Term | Definition (as given in the notes) |
|------|------------------------------------|
| **IF (Instruction Fetch)** | First pipeline stage that retrieves the next instruction from memory. |
| **ID (Instruction Decode)** | Second stage that decodes the fetched instruction and reads source registers. |
| **EX (Execute)** | Third stage where the ALU performs the required operation. |
| **MEM (Memory)** | Fourth stage that accesses data memory for load/store instructions. |
| **WB (Write‑Back)** | Fifth stage that writes results back to the register file. |
| **Structural hazard** | A conflict that occurs when two pipeline stages need the same hardware resource simultaneously. |
| **Data hazard** | A conflict caused by instruction dependencies; includes RAW, WAR, and WAW. |
| **RAW (Read‑After‑Write)** | A later instruction tries to read a register before an earlier instruction has written its new value. |
| **WAR (Write‑After‑Read)** | A later instruction attempts to write a register before an earlier instruction has read it. |
| **WAW (Write‑After‑Write)** | Two instructions write the same register, and the later write occurs before the earlier one. |
| **Forwarding (bypassing)** | A technique that supplies a needed result from a later pipeline stage directly to an earlier stage, resolving most RAW hazards. |

---

## 3. Practice Questions  

1. **(Easy)** List the five stages of a classic RISC pipeline in order.  
2. **(Easy)** Define a structural hazard in one sentence.  
3. **(Medium)** Explain why a RAW hazard can cause an incorrect result if not handled.  
4. **(Medium)** Which type of data hazard is *not* typically solved by forwarding?  
5. **(Challenge)** Consider the following two instructions in a 5‑stage pipeline:  

   ```
   add  R1, R2, R3   // writes R1
   sub  R4, R1, R5   // reads R1
   ```  

   Identify the hazard type and describe how forwarding would resolve it.

---

## 4. Answer Key with Explanations  

1. **Answer:** IF → ID → EX → MEM → WB  
   *Explanation:* These are the five sequential stages defined for the RISC pipeline.  

2. **Answer:** A structural hazard occurs when two pipeline stages need the same hardware resource at the same time.  
   *Explanation:* The conflict forces the pipeline to stall or otherwise resolve the resource contention.  

3. **Answer:** In a RAW hazard, the later instruction reads a register before the earlier instruction has written the correct value, so the later instruction may use an old (stale) value, leading to an incorrect computation.  
   *Explanation:* The pipeline must ensure the write completes before the read, otherwise the data used is wrong.  

4. **Answer:** WAR and WAW hazards are not typically solved by forwarding.  
   *Explanation:* Forwarding only supplies results from later stages to earlier stages to fix RAW dependencies. WAR and WAW involve ordering of writes and reads, which forwarding does not address.  

5. **Answer:**  
   - **Hazard type:** RAW (Read‑After‑Write) – the `sub` instruction reads `R1` before the `add` instruction has written its result.  
   - **Forwarding solution:** The result of the `add` is produced at the end of the EX stage (or early MEM stage). Forwarding routes this result directly to the EX stage of the `sub` instruction, allowing `sub` to use the correct, newly computed value of `R1` without waiting for the `add` to reach WB.  

   *Explanation:* By bypassing the intermediate register write‑back, the pipeline avoids a stall and maintains correct program behavior.