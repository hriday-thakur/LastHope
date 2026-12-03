**Study Pack – ML301: Gradient Descent**  

---

### 1. Concise Summary  
- **Gradient descent** is an algorithm for finding the values of model weights that minimize a loss function.  
- At each step the weights are changed by moving **opposite** to the gradient (the direction of steepest increase).  
- The update rule is:  

\[
\mathbf{w} \leftarrow \mathbf{w} - \text{lr} \times \nabla_{\mathbf{w}} \text{Loss}
\]

where **lr** is the **learning rate**.  
- Choosing an appropriate learning rate is crucial: too large can overshoot the minimum, too small makes learning very slow.  
- This lecture does **not** cover batch size, Adam optimizer, or momentum.

---

### 2. Key Terms & Definitions  

| Term | Definition (as used in the lecture) |
|------|--------------------------------------|
| **Gradient Descent** | An iterative method that updates model weights by subtracting a scaled gradient, aiming to reduce the loss. |
| **Weight (w)** | The parameters of the model that are adjusted during training. |
| **Gradient (grad)** | The vector of partial derivatives of the loss with respect to each weight; indicates the direction of steepest increase. |
| **Learning Rate (lr)** | A positive scalar that controls how big each weight update is. Must be chosen carefully. |
| **Update Rule** | The formula `w = w - lr * grad` that tells how to change the weights at each iteration. |

---

### 3. Practice Questions  

1. **Basic** – Write the gradient‑descent update equation for a weight vector **w**.  
2. **Conceptual** – Why must the learning rate be chosen carefully? List two possible problems if it is set incorrectly.  
3. **Application** – Suppose the current weight is **w = 3**, the gradient at this point is **grad = 4**, and the learning rate is **lr = 0.1**. What is the new weight after one update?  
4. **True/False** – The gradient points in the direction of the steepest decrease of the loss function.  
5. **Discussion** – The lecture does not cover momentum. Briefly explain, in one sentence, what “momentum” would add to the basic gradient‑descent update (use only the idea that it is an *extension* of the basic rule).

---

### 4. Answer Key with Explanations  

1. **Answer:** `w ← w – lr × grad`  
   **Explanation:** The rule subtracts the product of the learning rate and the gradient from the current weight.

2. **Answer:**  
   - **Too large lr:** The update may overshoot the minimum and cause divergence (the loss can increase).  
   - **Too small lr:** Learning becomes very slow; many iterations are needed to reach a good solution.  
   **Explanation:** The learning rate scales the step size; inappropriate scaling harms convergence.

3. **Answer:** New weight = 3 – 0.1 × 4 = 3 – 0.4 = **2.6**  
   **Explanation:** Plug the numbers into the update rule: `w_new = w - lr * grad`.

4. **Answer:** **False**  
   **Explanation:** The gradient points in the direction of steepest *increase* of the loss; we move opposite to it to decrease the loss.

5. **Answer:** Momentum adds a term that incorporates the previous update direction, helping the algorithm move faster along consistent slopes.  
   **Explanation:** This description stays within the lecture’s scope by noting that momentum is an *extension* of the basic rule without detailing its formula.