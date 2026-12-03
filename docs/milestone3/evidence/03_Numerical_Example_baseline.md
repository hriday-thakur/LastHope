**CS301 – Cache AMAT Study Pack**  

---

## 1. Summary  

- **Average Memory Access Time (AMAT)** measures how long a processor typically waits for a memory reference.  
- The AMAT formula is:  

\[
\text{AMAT} = \text{Hit\_Time} + (\text{Miss\_Rate} \times \text{Miss\_Penalty})
\]

- In the example from the lecture:  

  - Hit Time = **2 cycles**  
  - Miss Rate = **0.05** (5 %)  
  - Miss Penalty = **100 cycles**  

  Substituting:  

  \[
  \text{AMAT} = 2 + (0.05 \times 100) = 2 + 5 = \mathbf{7\;cycles}
  \]

---

## 2. Key Terms  

| Term | Definition (as used in the notes) |
|------|-----------------------------------|
| **Hit_Time** | The number of processor cycles needed when the requested data is found in the cache. |
| **Miss_Rate** | The fraction (or percentage) of memory accesses that are not found in the cache. |
| **Miss_Penalty** | The extra cycles required to fetch the data from the next level of memory when a miss occurs. |
| **AMAT (Average Memory Access Time)** | The overall average number of cycles per memory access, combining hits and misses using the formula above. |
| **Cycle** | A single clock tick of the processor; the basic time unit used in the calculations. |

---

## 3. Practice Questions  

1. **Basic calculation**  
   If Hit_Time = 3 cycles, Miss_Rate = 0.10, and Miss_Penalty = 80 cycles, what is the AMAT?  

2. **Understanding components**  
   In the original example (Hit_Time = 2, Miss_Rate = 0.05, Miss_Penalty = 100), how many cycles are contributed by misses alone?  

3. **Changing the miss rate**  
   Keeping Hit_Time = 2 cycles and Miss_Penalty = 100 cycles, what would the AMAT be if the Miss_Rate were reduced to 0.02?  

4. **Effect of a larger miss penalty**  
   With Hit_Time = 2 cycles and Miss_Rate = 0.05, what AMAT results if the Miss_Penalty increases to 150 cycles?  

5. **Conceptual**  
   Explain in one sentence why a lower Miss_Rate improves the AMAT, even if Hit_Time and Miss_Penalty stay the same.  

---

## 4. Answer Key with Explanations  

1. **Answer:** 11 cycles  
   - Calculation: AMAT = 3 + (0.10 × 80) = 3 + 8 = **11 cycles**.  

2. **Answer:** 5 cycles  
   - Miss contribution = Miss_Rate × Miss_Penalty = 0.05 × 100 = **5 cycles**.  

3. **Answer:** 4 cycles  
   - AMAT = 2 + (0.02 × 100) = 2 + 2 = **4 cycles**.  

4. **Answer:** 7.5 cycles  
   - AMAT = 2 + (0.05 × 150) = 2 + 7.5 = **7.5 cycles**.  

5. **Answer:** A lower Miss_Rate means fewer accesses incur the large Miss_Penalty, so the average time per access (AMAT) becomes smaller.  

---  

*Use these questions to test your grasp of the AMAT formula and how each parameter influences the overall memory performance.*