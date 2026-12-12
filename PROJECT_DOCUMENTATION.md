# FINAL YEAR PROJECT DOCUMENTATION
## Blockchain-Based Agricultural Product Traceability System Using Python

### 1. Abstract
The project presents an academic prototype for tracking agricultural products through production, processing, transportation and sales. Traditional traceability records may be fragmented across supply-chain participants. The proposed prototype combines a relational database with a hash-linked ledger. Product and event information is stored in SQLite, while each registration or supply-chain event is represented in a blockchain block. SHA-256 generates a digest for each block, and each block stores the previous block's digest. A verification function recalculates hashes and checks links to identify accidental or deliberate changes. QR codes provide a convenient way to open a product's traceability page.

### 2. Problem statement
Agricultural products pass through multiple supply-chain stages. If records are incomplete, inconsistent or modified, consumers and supply-chain participants may find it difficult to establish the product's history. A traceability application is required to record relevant stages and provide an integrity check for stored records.

### 3. Objectives
- Register agricultural products and their origin details.
- Record production, processing, transportation, storage and sales activities.
- Maintain a hash-linked sequence of records.
- Verify the integrity of the ledger using SHA-256.
- Provide QR-based access to product history.
- Demonstrate detection of modified ledger data.

### 4. Proposed system
The user registers a product through a Flask web interface. Product information is stored in SQLite and a registration record is added to the ledger. Each later supply-chain update is stored as an event and added to a new block. The new block includes its index, timestamp, event data, previous block hash and its own SHA-256 hash. A consumer can view the product history through its page or QR code. The verification page checks the stored block hashes and chain links.

### 5. System architecture
```text
Farmer / Processor / Transporter / Seller
                  |
                  v
        Flask Web Application
                  |
          +-------+-------+
          |               |
          v               v
    SQLite Database   Python Blockchain
    - Products        - Block index
    - Events          - Timestamp
                      - Event data
                      - Previous hash
                      - SHA-256 hash
          |               |
          +-------+-------+
                  |
                  v
       Consumer Traceability Page
                  |
             QR Code Access
```

### 6. Modules
1. **Product Registration:** captures product name, variety, farmer, farm location and harvest date.
2. **Supply-chain Event Management:** records the stage, description, responsible actor, location and event time.
3. **Blockchain Management:** creates blocks and links each block to the previous block.
4. **Integrity Verification:** recalculates hashes and checks previous-hash references.
5. **QR Code Generation:** creates a QR code containing the product page URL.
6. **Consumer Traceability:** displays the product's origin and recorded history.

### 7. Algorithm
**Block creation**
1. Receive a product-registration record or traceability event.
2. Read the last block in the ledger.
3. Set the new block index to the previous index plus one.
4. Store the current timestamp and event data.
5. Copy the previous block's hash into the new block.
6. Serialize the block fields in a consistent order.
7. Calculate the SHA-256 digest.
8. Save the block in the database.

**Verification**
1. Read all blocks in ascending index order.
2. Recalculate the hash of each block.
3. Compare the calculated hash with the stored hash.
4. For every block after the genesis block, compare its previous hash with the prior block's hash.
5. Report valid only if all checks pass.

### 8. SHA-256 explanation
SHA-256 is a cryptographic hash function that produces a 256-bit digest, commonly represented as 64 hexadecimal characters. A small change in input produces a different digest. The prototype uses SHA-256 to calculate each block hash. Hashing supports integrity checking; it does not encrypt the data.

### 9. Software and hardware requirements
**Software:** Python 3.10 or later, Flask, SQLite, qrcode, modern web browser, VS Code or another editor.

**Suggested hardware:** dual-core processor or better, 4 GB RAM or more, and sufficient disk space for Python packages and project files.

### 10. Installation and execution
1. Install Python 3.10 or later.
2. Extract the project folder.
3. Open a terminal in the project folder.
4. Run `python -m venv venv`.
5. Activate it using `venv\\Scripts\\activate` on Windows.
6. Run `pip install -r requirements.txt`.
7. Run `python app.py`.
8. Visit `http://127.0.0.1:5000`.

### 11. Sample test cases
| Test | Input/action | Expected result |
|---|---|---|
| Product registration | Enter valid product and farmer details | Product code created and block added |
| Event recording | Add a processing event | Event appears in history and a new block is added |
| QR generation | Select Download QR code | QR image is generated |
| Valid-chain check | Verify unchanged ledger | Valid message displayed |
| Tampering check | Use demo tampering route | Hash mismatch is reported |

### 12. Expected output
The dashboard displays registered products, event count and block count. The product page displays product origin and supply-chain events. The verification page displays the integrity result and block details. The QR code opens the product traceability page when the application is reachable.

### 13. Advantages
- Provides a structured product history.
- Makes changes to recorded blocks detectable through hash verification.
- Connects product records to QR-based lookup.
- Uses a database for convenient record retrieval.
- Provides a practical demonstration of blockchain fundamentals.

### 14. Limitations and future enhancement
This version is a centralized academic simulation and does not provide distributed consensus or protection against an administrator who can rewrite the entire database and recompute all hashes. Future versions can integrate Hyperledger Fabric, permissioned participant identities, PBFT-style consensus, secure key management, encrypted private data, IoT sensor feeds, cloud deployment and role-based authentication.

### 15. Conclusion
The project demonstrates how a database and a hash-linked ledger can be combined to record agricultural product history and detect modifications to recorded blocks. QR-based lookup helps consumers access traceability details. The prototype provides a foundation for a more advanced permissioned blockchain implementation.

### 16. Reference
Yang, X., Li, M., Yu, H., Wang, M., Xu, D., and Sun, C. (2021). “A Trusted Blockchain-Based Traceability System for Fruit and Vegetable Agricultural Products.” IEEE Access, 9, DOI: 10.1109/ACCESS.2021.3062845.
