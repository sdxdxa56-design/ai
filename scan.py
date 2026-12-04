import argparse
import subprocess
import json

def run_command(cmd, timeout=600):
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace'
        )
        return result.stdout, result.returncode
    except Exception as e:
        return f"Error: {str(e)}", -1

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    args = parser.parse_args()

    print(f"[*] Starting scan for: {args.target}")
    
    # 1. فحص المنافذ (Nmap)
    print("[*] Running Nmap...")
    nmap_cmd = ["nmap", "-F", "-sV", args.target]
    nmap_out, _ = run_command(nmap_cmd, timeout=300)

    # 2. فحص الثغرات (Nuclei)
    print("[*] Running Nuclei...")
    # تم إضافة -rl 5 لتقليل سرعة الفحص وتجنب حظر السيرفر
    nuclei_cmd = ["nuclei", "-u", args.target, "-silent", "-rl", "5"]
    nuclei_out, _ = run_command(nuclei_cmd, timeout=600)

    # تجميع النتائج
    result = {
        "target": args.target,
        "nmap_results": nmap_out.strip(),
        "nuclei_results": nuclei_out.strip() if nuclei_out else "No vulnerabilities found."
    }
    
    print("\n--- SCAN COMPLETE ---")
    print(json.dumps(result, indent=4, ensure_ascii=False))

if __name__ == "__main__":
    main()