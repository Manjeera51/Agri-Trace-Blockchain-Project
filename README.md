# AgriTrace — Blockchain-Based Agricultural Product Traceability System

## Project overview
AgriTrace is an academic web application demonstrating agricultural product traceability from farm to consumer. It uses a SQLite database for product/event records and a Python hash-linked ledger to make recorded events tamper-evident. Consumers can open a product's public traceability page using its QR code.

## Features
- Register agricultural products and farmers.
- Record production, processing, transportation, storage and sales events.
- Create a SHA-256 hash-linked block for each registration/event.
- Verify block hashes and previous-block links.
- Generate a QR code linking to a product traceability page.
- Run an intentional tampering demonstration to show integrity verification.

## Technology
Python 3.10+, Flask, SQLite, SHA-256, HTML, Bootstrap, qrcode.

## Installation (Windows)
1. Install Python 3.10 or later from https://www.python.org/downloads/.
2. Extract this ZIP file.
3. Open Command Prompt or VS Code terminal inside the extracted `agri_blockchain_traceability` folder.
4. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Start the application:

   ```bash
   python app.py
   ```

7. Open this address in your browser:

   `http://127.0.0.1:5000`

### Linux / macOS
Use `source venv/bin/activate` to activate the virtual environment.

## First demonstration
1. Select **Register Product**.
2. Example values:
   - Product name: Tomato
   - Variety: Hybrid
   - Farmer name: Ravi Kumar
   - Farm location: Ongole, Andhra Pradesh
   - Harvest date: choose a date
3. Save the product. A unique product code is generated and a registration block is added.
4. Open the product and add events:
   - Production — Crop harvested and graded — Ravi Kumar — Farm, Ongole
   - Processing — Tomatoes sorted and packed — Fresh Pack Unit — Ongole
   - Transportation — Shipment dispatched in refrigerated vehicle — ABC Logistics — Ongole to Vijayawada
   - Sales — Product received at retail shop — Green Mart — Vijayawada
5. Select **Download QR code**. Scan it while the Flask application is running and reachable from the scanning device.
6. Open **Verify Blockchain** to confirm integrity.
7. For a controlled demonstration, select **Run tampering demonstration**, then verify again. The verification should report a hash mismatch.

## Sample terminal output
```text
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

## Sample blockchain record (illustrative)
```json
{
  "index": 1,
  "data": {
    "type": "product_registered",
    "product_code": "AGRI-261211123456",
    "name": "Tomato",
    "farmer": "Ravi Kumar"
  },
  "previous_hash": "<64-character SHA-256 hash>",
  "hash": "<64-character SHA-256 hash>"
}
```
The exact timestamp, product code and hash values are generated at runtime and will differ on your computer.

## Run unit tests
```bash
python -m unittest discover -s tests -v
```

## Database
The application creates `traceability.db` automatically on first run. It contains:
- `products`: product and farmer information.
- `events`: supply-chain history and corresponding block index.
- `blocks`: block data, timestamp, previous hash and current hash.

## Important academic scope and limitations
This is a single-application educational blockchain simulation. It demonstrates hash chaining, traceability records, QR-based lookup and tamper detection. It does **not** implement a distributed peer-to-peer network, Hyperledger Fabric, PBFT consensus, digital identity certificates, ECC key authorization, or encrypted private-data collections. The reference paper uses a consortium blockchain with Hyperledger Fabric, CouchDB and MySQL and discusses a database-plus-blockchain storage model. These advanced features would require additional infrastructure and security design.

The demo tampering route intentionally modifies a stored block and is for local classroom demonstration only. Do not deploy this development server publicly. Use authentication, authorization, input validation, backups, HTTPS and production hosting before any real deployment.

## Research reference
Yang, X. et al., “A Trusted Blockchain-Based Traceability System for Fruit and Vegetable Agricultural Products,” IEEE Access, vol. 9, 2021, DOI: 10.1109/ACCESS.2021.3062845.


## Project Screenshots

### 1. Dashboard
![Dashboard](01-dashboard.webp)

### 2. Register Product
![Register Product](02-register-product.webp)

### 3. Blockchain Verification
![Blockchain Verification](03-blockchain-verification-demo.webp)

### 4. Product Details and Supply Chain
![Product Details](04-product-details-and-supply-chain.webp)

### 5. QR Code
![QR Code](05-product-qr-code.webp)
