**DB201 – Normalization Study Pack**

---

## 1. Concise Summary  

| Normal Form | What It Guarantees | How It Is Achieved |
|-------------|-------------------|--------------------|
| **1NF (First Normal Form)** | Every attribute holds **atomic (indivisible) values**. | Break down multi‑valued or composite fields into single‑value columns. |
| **2NF (Second Normal Form)** | No **partial dependencies** – a non‑key attribute cannot depend on only part of a composite primary key. | Move attributes that depend on a part of the key to a separate table. |
| **3NF (Third Normal Form)** | No **transitive dependencies** – non‑key attributes cannot depend on other non‑key attributes. | Remove attributes that are dependent on other non‑key attributes by creating new tables. |
| **BCNF (Boyce‑Codd Normal Form)** | Every **determinant** (an attribute that determines another) must be a **candidate key**. | Further decompose tables where a non‑key determinant exists. |

The progression from 1NF → 2NF → 3NF → BCNF reduces redundancy and update anomalies in relational databases.

---

## 2. Key Terms & Definitions  

| Term | Definition (simple) |
|------|---------------------|
| **Atomic value** | A value that cannot be divided into smaller meaningful parts within the database column. |
| **Partial dependency** | When a non‑key attribute depends on only **part** of a composite primary key, not the whole key. |
| **Transitive dependency** | When a non‑key attribute depends on another non‑key attribute (A → B and B → C, so A → C). |
| **Determinant** | An attribute (or set of attributes) that uniquely determines the value of another attribute. |
| **Candidate key** | A minimal set of attributes that can uniquely identify each row in a table. |
| **Primary key** | One of the candidate keys chosen to uniquely identify rows. |
| **Normalization** | The process of organizing tables to satisfy normal forms and reduce redundancy. |

---

## 3. Practice Questions  

1. **True / False:** A table that is in 1NF may still contain partial dependencies.  
2. Which normal form eliminates **transitive dependencies**?  
3. A relation has a composite primary key (StudentID, CourseID). The attribute *Grade* depends only on *StudentID*. Which normal form is violated?  
4. In BCNF, every determinant must be a **candidate key**. Explain why a table that is in 3NF might still violate BCNF.  
5. Arrange the following steps in the correct order of normalization:  
   a) Remove transitive dependencies  
   b) Ensure atomic values  
   c) Remove partial dependencies  
   d) Make every determinant a candidate key  

---

## 4. Answer Key with Explanations  

1. **True** – 1NF only requires atomic values; it does **not** address partial dependencies.  
2. **3NF** – By definition, Third Normal Form removes transitive dependencies.  
3. **2NF is violated** – Because *Grade* depends on only part of the composite key (*StudentID*), the table fails 2NF.  
4. **Explanation:** 3NF removes transitive dependencies, but it still allows a situation where a non‑key attribute determines another attribute (a determinant) that is **not** a candidate key. BCNF tightens the rule: any determinant must itself be a candidate key, so such tables must be further decomposed.  
5. Correct order: **b → c → a → d**  
   - **b)** First ensure atomic values (1NF).  
   - **c)** Then remove partial dependencies (2NF).  
   - **a)** Next eliminate transitive dependencies (3NF).  
   - **d)** Finally, enforce that every determinant is a candidate key (BCNF).