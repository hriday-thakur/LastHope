**Study Pack – DS202: Sorting Complexities**  

---

## 1. Concise Summary  

This lecture introduced two classic sorting algorithms—**Merge Sort** and **Quick Sort**—and compared their performance in three situations:

| Situation | Merge Sort | Quick Sort |
|-----------|------------|------------|
| **Best‑case time** | O(n log n) | O(n log n) |
| **Average‑case time** | O(n log n) | O(n log n) |
| **Worst‑case time** | O(n log n) | O(n²) |
| **Extra space needed** | O(n) | O(log n) |

Both algorithms run in **O(n log n)** for most inputs, but Quick Sort can degrade to **O(n²)** in the worst case, while Merge Sort always stays at **O(n log n)**. Merge Sort uses linear extra memory (O(n)), whereas Quick Sort needs only logarithmic extra memory (O(log n)).

---

## 2. Key Terms & Definitions  

| Term | Definition (based on the notes) |
|------|---------------------------------|
| **Merge Sort** | A divide‑and‑conquer sorting method whose time complexity is O(n log n) in the best, average, and worst cases, and requires O(n) extra space. |
| **Quick Sort** | A divide‑and‑conquer sorting method with O(n log n) best‑ and average‑case time, but O(n²) worst‑case time; it uses only O(log n) extra space. |
| **Best‑case** | The scenario where the algorithm runs as fast as possible; for both sorts this is O(n log n). |
| **Average‑case** | The expected running time for typical inputs; again O(n log n) for both sorts. |
| **Worst‑case** | The slowest possible running time; O(n log n) for Merge Sort, O(n²) for Quick Sort. |
| **Space complexity** | Amount of extra memory the algorithm needs beyond the input array. |
| **O‑notation** | A mathematical way to describe how the running time or space grows with the size of the input (n). |
| **O(n log n)** | Grows proportionally to *n* times the logarithm of *n*; typical for efficient comparison‑based sorts. |
| **O(n²)** | Grows proportionally to the square of *n*; much slower for large inputs. |
| **O(log n)** | Grows proportionally to the logarithm of *n*; very small extra memory usage. |
| **O(n)** | Grows linearly with *n*; moderate extra memory usage. |

---

## 3. Practice Questions (Mixed Difficulty)

1. **Recall** – What is the worst‑case time complexity of Quick Sort?  
2. **Comparison** – Which algorithm uses more extra memory, Merge Sort or Quick Sort?  
3. **True/False** – Merge Sort’s worst‑case time complexity is better (i.e., lower) than Quick Sort’s worst‑case time complexity.  
4. **Application** – If you need to sort a very large list on a system with limited memory, which algorithm would generally be a better choice based on the table, and why?  
5. **Analysis** – Explain why both algorithms have the same best‑case and average‑case time complexities even though their worst‑case complexities differ.

---

## 4. Answer Key with Explanations  

1. **Answer:** O(n²)  
   **Explanation:** The table lists Quick Sort’s worst‑case time as O(n²). This occurs when the pivot choices lead to highly unbalanced partitions.

2. **Answer:** Merge Sort uses more extra memory.  
   **Explanation:** Merge Sort’s space complexity is O(n), while Quick Sort’s is O(log n). Linear space (O(n)) is larger than logarithmic space (O(log n)).

3. **Answer:** True  
   **Explanation:** Merge Sort’s worst‑case is O(n log n), which grows slower than Quick Sort’s worst‑case O(n²). Therefore, Merge Sort’s worst‑case is “better.”

4. **Answer:** Quick Sort would generally be a better choice.  
   **Explanation:** Quick Sort only needs O(log n) extra space, which is much smaller than Merge Sort’s O(n) requirement. On a memory‑constrained system, the lower space usage is advantageous.

5. **Answer:** Both algorithms achieve O(n log n) in the best and average cases because they both use a divide‑and‑conquer strategy that repeatedly splits the list roughly in half and then combines results. The difference in worst‑case behavior comes from how the splits are performed: Merge Sort always splits evenly, guaranteeing O(n log n), while Quick Sort’s split quality depends on the pivot; a poor pivot can cause highly unbalanced splits, leading to O(n²).  

--- 

*Use this pack to review the core ideas, memorize the key terms, and test your understanding with the practice questions.*