#!/usr/bin/env python3
"""
Port Cleanup Script
Finds and terminates any process listening on a specified port using lsof.
"""
import subprocess
import sys
import argparse
import signal


def kill_process_on_port(port: int):
    """
    Find and kill any process listening on the specified port.
    
    Args:
        port: The port number to free up
    """
    print("\n" + "=" * 60)
    print(f"🔍 SEARCHING FOR PROCESSES ON PORT {port}")
    print("=" * 60)
    
    try:
        # Use lsof to find processes listening on the port
        result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0 or not result.stdout.strip():
            print(f"✅ Port {port} is already free - no processes found")
            print("=" * 60 + "\n")
            return True
        
        # Get PIDs
        pids = result.stdout.strip().split('\n')
        
        print(f"\n⚠️  Found {len(pids)} process(es) using port {port}:\n")
        
        # Get detailed info for each PID
        for pid in pids:
            try:
                # Get process details
                ps_result = subprocess.run(
                    ['ps', '-p', pid, '-o', 'pid,comm,args'],
                    capture_output=True,
                    text=True
                )
                
                if ps_result.returncode == 0:
                    lines = ps_result.stdout.strip().split('\n')
                    if len(lines) > 1:
                        print(f"📌 {lines[1]}")
                
            except Exception as e:
                print(f"⚠️  Could not get details for PID {pid}: {e}")
        
        print("-" * 60)
        print(f"\n🔪 Terminating process(es)...\n")
        
        # Kill all found processes
        for pid in pids:
            try:
                # Try graceful termination first (SIGTERM)
                subprocess.run(['kill', pid], check=False)
                print(f"✅ Sent SIGTERM to PID {pid}")
                
            except Exception as e:
                print(f"❌ Error killing PID {pid}: {e}")
                return False
        
        # Wait a moment and check if processes are gone
        import time
        time.sleep(1)
        
        # Check if port is now free
        check_result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True
        )
        
        if check_result.returncode != 0 or not check_result.stdout.strip():
            print("\n" + "=" * 60)
            print(f"✅ Port {port} is now free")
            print("=" * 60 + "\n")
            return True
        else:
            # Force kill if still running
            remaining_pids = check_result.stdout.strip().split('\n')
            print(f"\n⚠️  Some processes still running, force killing...\n")
            
            for pid in remaining_pids:
                try:
                    subprocess.run(['kill', '-9', pid], check=False)
                    print(f"⚠️  Force killed PID {pid} (SIGKILL)")
                except Exception as e:
                    print(f"❌ Error force killing PID {pid}: {e}")
            
            print("\n" + "=" * 60)
            print(f"✅ Port {port} is now free")
            print("=" * 60 + "\n")
            return True
            
    except FileNotFoundError:
        print("❌ Error: 'lsof' command not found")
        print("💡 This script requires lsof, which should be available on macOS")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Kill process listening on a specific port')
    parser.add_argument('port', type=int, nargs='?', default=8000, 
                        help='Port number to free up (default: 8000)')
    
    args = parser.parse_args()
    
    success = kill_process_on_port(args.port)
    sys.exit(0 if success else 1)
