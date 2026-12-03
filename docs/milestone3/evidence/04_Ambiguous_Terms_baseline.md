**Study Pack – SE201: Coupling & Cohesion**

---

## 1. Concise Summary  

- **Cohesion** describes how closely related the responsibilities inside a single module (e.g., a class or a micro‑service) are.  
- **High cohesion** is *desirable* because it makes a module easier to understand, test, and reuse.  
- **Coupling** measures the degree of inter‑dependence between different modules.  
- **Tight (or strong) coupling** should be *avoided*; loosely coupled modules can change independently and are more flexible.  
- In the lecture slides the word **“module”** is used generically for both **classes** (object‑oriented code) and **micro‑services** (distributed systems).  

---

## 2. Key Terms & Definitions  

| Term | Definition (based on the lecture notes) |
|------|------------------------------------------|
| **Module** | A unit of software; the slides treat classes and micro‑services as the same kind of module. |
| **Cohesion** | The degree to which the elements inside a module work together to achieve a single, well‑defined purpose. |
| **High Cohesion** | When a module’s responsibilities are tightly focused on one purpose; this is considered desirable. |
| **Coupling** | The amount of knowledge or reliance one module has about another module. |
| **Tight Coupling** | A strong inter‑dependence between modules; it should be avoided because it reduces flexibility and makes changes harder. |
| **Loose Coupling** | (Implied) Minimal inter‑dependence, the opposite of tight coupling, and therefore preferred. |

---

## 3. Practice Questions  

1. **True / False:** A module with high cohesion is easier to maintain than a module with low cohesion.  
2. Choose the best answer: Which of the following statements aligns with the lecture’s recommendation?  
   a) Tight coupling improves system performance.  
   b) High cohesion should be avoided.  
   c) Tight coupling should be avoided.  
   d) Low cohesion makes modules more reusable.  
3. Fill in the blank: In the lecture slides, the term “module” can refer to both __________ and __________.  
4. Explain in one sentence why tight coupling is undesirable.  
5. **Scenario:** You have a class that handles user authentication *and* also formats HTML reports. How would you assess its cohesion, and what change would you recommend based on the lecture’s guidance?

---

## 4. Answer Key with Explanations  

1. **True** – High cohesion means the module’s responsibilities are focused, which makes the code easier to understand, test, and modify.  

2. **c) Tight coupling should be avoided.** – The lecture explicitly states that tight coupling is undesirable.  

3. **classes** and **micro‑services** – The slide uses “module” to refer to both kinds of software components without distinction.  

4. **Explanation:** Tight coupling creates strong dependencies between modules, so a change in one module often forces changes in others, reducing flexibility and increasing maintenance effort.  

5. **Assessment & Recommendation:**  
   - **Cohesion assessment:** The class mixes two unrelated responsibilities (authentication and HTML formatting), indicating **low cohesion**.  
   - **Recommendation:** Split the class into two separate modules—one dedicated to authentication and another to report formatting—so each module achieves high cohesion, following the lecture’s guidance.