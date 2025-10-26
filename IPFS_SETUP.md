
# IPFS Setup Guide for Selective Disclosure System

## Using IPFS Desktop

If you have IPFS Desktop installed, you don't need to use the `ipfs daemon` command! Follow these steps:

### Step 1: Start IPFS Desktop

1. Open IPFS Desktop application
2. Look for the IPFS icon in your system tray (bottom right on Windows)
3. Make sure it shows "Status: Online" or "Status: Connected"
4. If it's offline, click on it and select "Start" or "Restart"

### Step 2: Test the Connection

Run the IPFS connection test script:

```bash
python test_ipfs_connection.py
```

This will:
- Check if IPFS Desktop is running
- Test the connection to IPFS API
- Verify upload/download functionality
- Show your IPFS node information

**Expected Output:**
```
✅ Successfully connected to IPFS!
📋 Node Information:
   Node ID: Qm...
   Agent Version: go-ipfs/0.x.x
   Protocol Version: ipfs/0.x.x
```

### Step 3: If Connection Fails

If you see connection errors:

1. **Check IPFS Desktop Status**
   - Right-click the IPFS icon in system tray
   - Make sure "Status" is "Online"

2. **Check API Settings**
   - In IPFS Desktop, go to Settings
   - Make sure "API Address" is: `http://127.0.0.1:5001`
   
3. **Restart IPFS Desktop**
   - Close and reopen IPFS Desktop
   - Wait for it to fully start

4. **Check Port 5001**
   - Make sure no other application is using port 5001
   - IPFS Desktop uses this port for the API

### Step 4: Run the Application

Once IPFS is connected, you can run the Selective Disclosure System:

```bash
python start.py
```

Or directly:

```bash
python app.py
```

## Troubleshooting

### "IPFS not available" Error

If you see this message in the application:
- Make sure IPFS Desktop is running
- Check that port 5001 is accessible
- Try restarting IPFS Desktop
- Run `python test_ipfs_connection.py` to diagnose the issue

### Alternative: Use IPFS CLI Daemon

If IPFS Desktop doesn't work, you can use the CLI:

```bash
# Windows (cmd)
ipfs daemon

# The daemon will run in the terminal
# Keep it running and open another terminal for the application
```

## Requirements

- Python 3.8+ with `requests` library installed
- IPFS Desktop running OR `ipfs daemon` command available
- No special IPFS Python libraries needed - we use direct HTTP API calls

## API Configuration

By default, the application connects to:
- **Host**: 127.0.0.1 (localhost)
- **Port**: 5001 (IPFS API port)

These settings are configured in `utils/ipfs_client.py`. If your IPFS Desktop uses different settings, you can modify them there.

## What the System Does with IPFS

1. **Upload**: When a document is verified, it's encrypted and uploaded to IPFS
2. **Storage**: IPFS returns a Content Identifier (CID) - a unique hash of the file
3. **Immutable**: Once uploaded, the file cannot be modified (immutability)
4. **Download**: Verifiers can download the encrypted file using the CID
5. **Decentralized**: The file is stored across the IPFS network

## Need Help?

- Check the IPFS Desktop logs in the Settings panel
- Run `python test_ipfs_connection.py` for detailed diagnostics
- Make sure firewall isn't blocking port 5001
- Check that IPFS Desktop shows "Connected to Peers"
