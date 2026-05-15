# Sinch Global SMS Gateway: Troubleshooting Guide (Internal Only)

**Document ID:** SIN-L2-9981  
**Version:** 2026.1  
**Classification:** Confidential - Sinch Engineering

## 1. Overview
This document provides L2 engineers with standard procedures for diagnosing and resolving common failures within the Sinch SMS Gateway (SSG) and the SMPP bind layer.

## 2. Common Error Codes & Root Causes

| Error Code | Description | Typical Root Cause | Recommended Action |
| :--- | :--- | :--- | :--- |
| **ERR_0x00000008** | System Throttle | The client has exceeded the agreed TPS (Transactions Per Second) on a specific bind. | Check bind limits in the Routing Manager; advise client to spread load across more binds. |
| **ERR_0x0000000B** | Invalid Destination Address | The MSISDN format is incorrect or the prefix is not supported by the upstream carrier. | Verify E.164 format. Check if the country prefix is active in the routing table. |
| **ERR_504_GW_TO** | Downstream Timeout | The Sinch Internal SMSC did not receive an ACK from the operator gateway within 5000ms. | Check VPN status with the operator; analyze logs for peer IP packet loss. |
| **ERR_DB_CON_FAIL** | Database Handshake Failure | Connection pool exhausted due to sudden surge in delivery receipts (DLR). | Scale the DLR-processor microservice or check DB locking status. |
| **ERR_AUTH_REJECT** | Credential Mismatch | API Key or Bind Password rotated without updating the client-side configuration. | Confirm the last credential update timestamp in the Admin Portal. |

## 3. Log Forensics Procedures
When searching through application logs (`/var/log/sinch/gateway.log`), use the following patterns:

- **For Throttling:** `grep "0x00000008" | awk '{print $5}'` to identify the source IP.
- **For Connection Issues:** Look for `TCP_RESET` or `SSL_HANDSHAKE_FAILED` messages around the timestamp of the Jira ticket.

## 4. Testing & Reproduction
To reproduce a throttle issue in the **Sandbox Environment**, use the Sinch Stress-Test tool:
```bash
./sinch-tester --target sandbox-gw.sinch.com --tps 100 --duration 60s
```
If the gateway returns `0x00000008`, the throttle logic is functioning as per the current routing policy.

---
*Copyright © 2026 Sinch AB. All rights reserved.*
