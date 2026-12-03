**CS101 – Operating Systems Study Pack**  
*(Based only on the provided lecture notes)*  

---

## 1. Concise Summary  

- **Process:** A program that is currently running (i.e., in execution).  
- **Thread:** The smallest unit of CPU work that can be scheduled inside a process.  
- **Memory Relationship:**  
  - Threads **share** the same address space (they see the same memory).  
  - Separate processes have **isolated** memory; one process cannot directly see another’s address space.  

---

## 2. Key Terms & Definitions  

| Term | Definition (from lecture notes) |
|------|---------------------------------|
| **Process** | A program in execution. |
| **Thread** | The smallest unit of CPU execution within a process. |
| **Address Space** | The set of memory locations that a thread or process can access. |
| **Shared Address Space** | When multiple threads use the same memory area. |
| **Isolated Memory** | When each process has its own separate memory area, invisible to other processes. |

---

## 3. Practice Questions  

1. **Recall:** What is the definition of a *process*?  
2. **Recall:** How does a *thread* differ from a process in terms of execution?  
3. **Understanding:** If two threads belong to the same process, what do they share?  
4. **Understanding:** Why can one process not directly read the memory of another process?  
5. **Application:** Imagine a program that creates two threads to perform calculations simultaneously. Explain, using the notes, why these threads can easily exchange data with each other.

---

## 4. Answer Key with Explanations  

1. **Answer:** A process is a program in execution.  
   *Explanation:* The notes state that a process is simply a running program.  

2. **Answer:** A thread is the smallest unit of CPU execution within a process.  
   *Explanation:* While a process is the whole running program, a thread is a tiny piece of work that the CPU can schedule inside that process.  

3. **Answer:** They share the same address space.  
   *Explanation:* The notes specify that threads share the same address space, meaning they see the same memory.  

4. **Answer:** Because processes have isolated memory.  
   *Explanation:* Each process’s memory is isolated from others, preventing direct access between processes.  

5. **Answer:** The two threads can easily exchange data because they share the same address space.  
   *Explanation:* Since threads within the same process use the same memory area, any data written by one thread is immediately visible to the other, enabling straightforward data sharing.  

---  

*Study tip:* Remember the contrast **“threads share – processes isolate”**; this helps you quickly decide whether two units of execution can see each other’s memory.