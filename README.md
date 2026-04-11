# Advanced Database Systems
Here’s a **concise, high-quality summary** you can place in your **root README**:

---

## 📌 Phase 1 — Buffer Pool with Pluggable Replacement Policies

In this phase, we implemented a **Buffer Pool Manager** that simulates how database systems manage pages in memory. The buffer pool stores a fixed number of pages and handles **page requests (hits and misses)** while applying different **eviction policies** when the buffer is full.

The system follows a **modular design** where:

* The **BufferPool** is responsible for managing memory (frames and page table)
* The **replacement policies** are implemented as **separate classes with independent metadata**

This separation allows policies to:

* Track their own information (e.g., recency, access history, reference bits)
* Decide which page to evict without directly modifying buffer contents

The following policies were implemented and compared:

* **LRU** — evicts the least recently used page
* **LRU-K** — considers the K-th most recent access for better decision-making
* **Clock** — uses a circular structure with reference bits (efficient LRU approximation)
* **2Q** — combines FIFO and LRU using multiple queues to reduce cache pollution

This design enables **flexibility, extensibility, and clear comparison** between different replacement strategies, reflecting real-world buffer management techniques used in database systems.
