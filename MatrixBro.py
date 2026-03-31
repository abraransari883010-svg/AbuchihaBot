import os
import sys
import re
from datetime import datetime

# Terminal Colors
GREEN = "\033[1;32m"
BLUE = "\033[1;34m"
RED = "\033[1;31m"
CYAN = "\033[1;36m"
YELLOW = "\033[1;33m"
MAGENTA = "\033[1;35m"
RESET = "\033[0m"

# PRO VERSION - SMART PATTERNS
IMPORTANT_PATTERNS = {
    "HOOK_SIGNATURE": bytes.fromhex("51 00 00 58 20 02 1F D6"),
    "FULL_PATTERN": bytes.fromhex("00 00 80 D2 C0 03 5F D6"),
    "PARTIAL_PATTERN": bytes.fromhex("C0 03 5F D6"),
    "ROOT_BYPASS": bytes.fromhex("20 00 80 D2 C0 03 5F D6")
}

PATCH_ROOT_CHECK = {
    "pattern": bytes.fromhex("20 00 80 D2 C0 03 5F D6"),
    "replacement": bytes.fromhex("00 00 80 D2 C0 03 5F D6")
}

# AUTO UPDATE FUNCTION
LIBS_CONFIG = {
    "anogs": {
        "name": "Anogs", 
        "file": None,
        "search_paths": [        
            "Anogs/libanogs.so",
            "/storage/emulated/0/MatrixDump/libanogs.so"
        ]
    },
    "hdmpve": {
        "name": "hdmvp",
        "file": None,
        "search_paths": [
            "hdmpve/libhdmpve.so",
            "/storage/emulated/0/MatrixDump/libhdmpve.so"
        ]
    },
    "TblueData": {
        "name": "TblueData",
        "file": None,
        "search_paths": [
            "TBlueData/libTBlueData.so",
            "/storage/emulated/0/MatrixDump/libTBlueData.so"
        ]
    },
    "ue4": {
        "name": "UE4",
        "file": None,
        "search_paths": [
            "UE4/libUE4.so",
            "/storage/emulated/0/MatrixDump/libUE4.so"
        ]
    },
    "antsvoice": {
        "name": "AntsVoice",
        "file": None,
        "search_paths": [
            "AntsVoice/libAntsVoice.so",
            "/storage/emulated/0/MatrixDump/libAntsVoice.so",
            "/storage/emulated/0/MatrixDump/AntsVoice.so"
        ]
    },
    "rooster_nn": {
        "name": "RoosterNN",
        "file": None,
        "search_paths": [
            "RoosterNN/libRoosterNN.so",
            "/storage/emulated/0/MatrixDump/libRoosterNN.so",
            "/storage/emulated/0/MatrixDump/RoosterNN.so"
        ]
    }
}

def get_auto_range(file_path):
    """Automatically calculate range from file size"""
    if os.path.exists(file_path):
        file_size = os.path.getsize(file_path)
        # Use 99.5% of file size for safe scanning
        safe_end = int(file_size * 0.995)
        return 0x0, safe_end
    return 0x0, 0x0

def progress_bar(progress, total, bar_length=40):
    percent = 100 * (progress / float(total))
    filled_len = int(bar_length * progress // total)
    bar = '█' * filled_len + '░' * (bar_length - filled_len)
    sys.stdout.write(f"\r{BLUE}Progress: |{bar}| {percent:.1f}%{RESET}")
    sys.stdout.flush()

def find_library_files():
    print(f"{CYAN}🔍 PRO SCANNER - Made By MatrixBro{RESET}")
    
    found_libs = {}
    
    for lib_type, config in LIBS_CONFIG.items():
        lib_name = config["name"]
        print(f"\n{YELLOW}📦 Searching {lib_name}...{RESET}")
        
        for search_path in config["search_paths"]:
            if os.path.exists(search_path):
                file_size = os.path.getsize(search_path)
                start_addr, end_addr = get_auto_range(search_path)
                
                LIBS_CONFIG[lib_type]["file"] = search_path
                print(f"{GREEN}   ✅ Found: {os.path.basename(search_path)}{RESET}")
                print(f"{CYAN}   🆔️ Library Size: 0x{start_addr:X} - 0x{end_addr:X} (0x{file_size:X}){RESET}")
                
                found_libs[lib_type] = {
                    "name": lib_name,
                    "file": search_path,
                    "start": start_addr,
                    "end": end_addr,
                    "size": file_size
                }
                break
        else:
            print(f"{RED}   ❌ {lib_name} not found{RESET}")
    
    return found_libs

def find_dump_files():
    possible_paths = ["DUMP", "dump", "/storage/emulated/0/MatrixDump/DUMP"]
    
    dump_path = None
    for path in possible_paths:
        if os.path.exists(path) and os.path.isdir(path):
            dump_path = path
            break
    
    if not dump_path:
        print(f"{RED}❌ DUMP folder not found!{RESET}")
        return []
    
    so_files = []
    for item in os.listdir(dump_path):
        if item.endswith('.so') and os.path.isfile(os.path.join(dump_path, item)):
            so_files.append(item)
    
    print(f"{GREEN}✅ Found {len(so_files)} dump files{RESET}")
    return [(f, os.path.join(dump_path, f)) for f in so_files]

def extract_lib_name(filename):
    name = filename.lower()
    if "anogs" in name or "ano" in name:
        return "Anogs"
    elif "ue4" in name:
        return "UE4"
    else:
        if "start" in name and "address" in name:
            if "anogs" in name:
                return "Anogs"
            elif "ue4" in name:
                return "UE4"
        return "Unknown"

def is_important_pattern(data, offset):
    """PRO VERSION: Only detect important patterns"""
    for pattern_name, pattern_bytes in IMPORTANT_PATTERNS.items():
        if offset + len(pattern_bytes) <= len(data):
            if data[offset:offset + len(pattern_bytes)] == pattern_bytes:
                return pattern_name, pattern_bytes
    return None, None

def scan_single_dump_pro(original_path, dump_path, start_offset, end_offset, log_file, lib_name):
    """PRO VERSION - Only important hooks"""
    print(f"{CYAN}🔄 PRO SCAN - {lib_name}{RESET}")
    print(f"{YELLOW}Original: {os.path.basename(original_path)}{RESET}")
    print(f"{YELLOW}Dump: {os.path.basename(dump_path)}{RESET}")
    
    if not os.path.exists(original_path) or not os.path.exists(dump_path):
        print(f"{RED}❌ Files not found{RESET}")
        return 0

    try:
        with open(original_path, "rb") as f1:
            original_data = f1.read()
        with open(dump_path, "rb") as f2:
            dump_data = f2.read()
    except Exception as e:
        print(f"{RED}❌ Error reading files: {e}{RESET}")
        return 0

    file_size = min(len(original_data), len(dump_data), end_offset)
   # print(f"{CYAN}📏 Scan Range: 0x{start_offset:X} - 0x{file_size:X}{RESET}")
    
    # Ensure directory
    os.makedirs(os.path.dirname(log_file) if os.path.dirname(log_file) else ".", exist_ok=True)
    
    log_abs_path = os.path.abspath(log_file)
    print(f"{CYAN}📝 Log: {log_abs_path}{RESET}")
    
    # Write header
    try:
        with open(log_abs_path, "w", encoding='utf-8') as log:
            log.write(f"=== MATRIX BRO DUMP PVT TOOL ===\n")
            log.write(f"Library: {lib_name}\n")
            log.write(f"Scan Time: {datetime.now()}\n")
            log.write(f"Original: {os.path.basename(original_path)}\n")
            log.write(f"Dump: {os.path.basename(dump_path)}\n")
            #log.write(f"Auto Range: 0x{start_offset:X} - 0x{file_size:X}\n")
            log.write("=" * 50 + "\n\n")
    except Exception as e:
        print(f"{RED}❌ Error creating log: {e}{RESET}")
        return 0

    hooks_found = 0
    print(f"{CYAN}🔎 Smart scanning for important patterns...{RESET}")
    
    i = start_offset
    step = 10000
    
    while i < file_size:
        if i % step == 0:
            progress_bar(i, file_size)
            
        if original_data[i] != dump_data[i]:
            # Check if this is an important pattern
            pattern_name, pattern_bytes = is_important_pattern(dump_data, i)
            
            if pattern_name:
                if pattern_name == "HOOK_SIGNATURE":
                    # Hook with size
                    start = i
                    end = i + 16  # Your hook size
                    hex_str = ' '.join(f"{dump_data[i + j]:02X}" for j in range(min(16, end-i)))
                    log_line = f"0x{i:06X} HOOK OFFSET"
                    print(f"{RED}🎯 HOOK: 0x{i:06X}{RESET}")
                    
                    with open(log_abs_path, "a", encoding='utf-8') as log:
                        log.write(log_line + "\n")
                    hooks_found += 1
                    i = end
                    
                else:
                    # Pattern found
                    hex_str = ' '.join(f"{dump_data[i + j]:02X}" for j in range(len(pattern_bytes)))
                    log_line = f"0x{i:06X} {hex_str} // {pattern_name}"
                    
                    if pattern_name == "FULL_PATTERN":
                        print(f"{YELLOW}🔧 FULL: 0x{i:06X}{RESET}")
                    elif pattern_name == "PARTIAL_PATTERN":
                        print(f"{BLUE}📝 PARTIAL: 0x{i:06X}{RESET}")
                    
                    with open(log_abs_path, "a", encoding='utf-8') as log:
                        log.write(log_line + "\n")
                    hooks_found += 1
                    i += len(pattern_bytes)
            else:
                # Skip unimportant differences
                i += 1
        else:
            i += 1
    
    progress_bar(file_size, file_size)
    print()

    # Final log entry
    try:
        with open(log_abs_path, "a", encoding='utf-8') as log:
            log.write(f"\n" + "=" * 50 + "\n")
            log.write(f"TOTAL IMPORTANT HOOKS: {hooks_found}\n")
            log.write(f"LIBRARY: {lib_name}\n")
            log.write(f"SCAN COMPLETED: {datetime.now()}\n")
    except Exception as e:
        print(f"{RED}❌ Error writing log: {e}{RESET}")

    if os.path.exists(log_abs_path):
        log_size = os.path.getsize(log_abs_path)
        print(f"{GREEN}✅ Log created: {log_size} bytes{RESET}")
    else:
        print(f"{RED}❌ Log not created{RESET}")

    return hooks_found

def patch_binary_pro(dump_path, output_path):
    """PRO VERSION Patching"""
    print(f"{CYAN}🔧 PRO Patching...{RESET}")
    
    if not os.path.exists(dump_path):
        print(f"{RED}❌ Dump file not found{RESET}")
        return False

    try:
        with open(dump_path, "rb") as f:
            data = bytearray(f.read())

        patched = False
        pattern = PATCH_ROOT_CHECK["pattern"]
        replacement = PATCH_ROOT_CHECK["replacement"]
        
        idx = 0
        while idx < len(data):
            idx = data.find(pattern, idx)
            if idx == -1:
                break
                
            print(f"{GREEN}✅ Pattern at 0x{idx:X}, patching...{RESET}")
            data[idx:idx+len(pattern)] = replacement
            patched = True
            idx += len(pattern)

        if patched:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(data)
            print(f"{GREEN}✅ Patched: {output_path}{RESET}")
            return True
        else:
            print(f"{YELLOW}⚠️ No patterns to patch{RESET}")
            return False
            
    except Exception as e:
        print(f"{RED}❌ Patching failed: {e}{RESET}")
        return False

def scan_all_dumps_pro(found_libs, dump_files):
    """PRO VERSION - Scan all dumps for all libraries"""
    print(f"{MAGENTA}🚀 PRO MODE - Scanning all libraries{RESET}")
    
    base_path = "/storage/emulated/0/MatrixDump"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    total_results = {}
    
    for lib_type, lib_info in found_libs.items():
        lib_name = lib_info['name']
        lib_file = lib_info['file']
        start_addr = lib_info['start']
        end_addr = lib_info['end']
        
        print(f"\n{GREEN}{'='*60}{RESET}")
        print(f"{MAGENTA}📦 Processing {lib_name} Library{RESET}")
        print(f"{GREEN}{'='*60}{RESET}")
        
        lib_hooks = 0
        processed = 0
        
        for dump_name, dump_path in dump_files:
            detected_type = extract_lib_name(dump_name)
            if detected_type == lib_name or detected_type == "Unknown":
                processed += 1
                print(f"\n{YELLOW}🔄 {processed}/{len(dump_files)}: {dump_name}{RESET}")
                
                clean_name = re.sub(r'[\(\)\-\s]', '_', dump_name.replace('.so', ''))
                log_file = os.path.join(base_path, f"Dump_{lib_name}_MatrixBro.cpp")
                
                hooks_count = scan_single_dump_pro(lib_file, dump_path, start_addr, end_addr, log_file, lib_name)
                lib_hooks += hooks_count
                
                # Patching
                patched_output = os.path.join(base_path, f"PRO_{lib_name}_{clean_name}_{timestamp}.so")
                patch_binary_pro(dump_path, patched_output)
                
        total_results[lib_name] = lib_hooks
        print(f"\n{GREEN}🎯 {lib_name} Total: {lib_hooks} hooks{RESET}")
    
    return total_results

def main():
    os.system("clear")
    
    # PRO VERSION BANNER
    print(f"{GREEN}{'='*60}{RESET}")
    print(f"{GREEN}     MATRIX BRO DUMP TOOL {RESET}")
    print(f"{GREEN}      ALL LIBRARIES TOOL{RESET}")
    print(f"{GREEN}{'='*60}{RESET}")
    print()

    # Auto detect libraries with auto range
    found_libs = find_library_files()
    
    if not found_libs:
        print(f"{RED}❌ No libraries found!{RESET}")
        return
    
    # Show detected libraries
    print(f"\n{CYAN}📚 Detected Libraries:{RESET}")
    for lib_type, lib_info in found_libs.items():
      #  print(f"{GREEN}✅ {lib_info['name']}: 0x{lib_info['start']:X} - 0x{lib_info['end']:X}{RESET}")
        print(f"{RED}♻️ {lib_info['name']} {RESET}")

    # Dump files
    dump_files = find_dump_files()
    if not dump_files:
        print(f"{RED}❌ No dump files found! Dump Folder Dump file Dale{RESET}")
        return

    # PRO SCAN OPTIONS
    print(f"\n{CYAN}🔧 PRO SCAN OPTIONS:{RESET}")
    print(f"{GREEN}1. SCAN ALL LIBRARIES (Recommended){RESET}")
    print(f"{GREEN}2. Scan single library{RESET}")
    
    try:
        choice = input(f"\n{YELLOW}Select option (1/2): {RESET}").strip()
        
        if choice == "1":
            # PRO MODE - Scan all libraries
            results = scan_all_dumps_pro(found_libs, dump_files)
            
            # FINAL SUMMARY
            print(f"\n{GREEN}{'='*60}{RESET}")
            print(f"{MAGENTA}🎉 PRO SCAN COMPLETED!{RESET}")
            print(f"{GREEN}{'='*60}{RESET}")
            for lib_name, hooks in results.items():
                print(f"{CYAN}📦 {lib_name}: {hooks} important hooks{RESET}")
            print(f"{GREEN}{'='*60}{RESET}")
            
        elif choice == "2":
            # Single library scan
            print(f"\n{CYAN}🎯 Select Library:{RESET}")
            options = list(found_libs.keys())
            for idx, lib_type in enumerate(options, 1):
                lib_info = found_libs[lib_type]
                print(f"{GREEN}{idx}. {lib_info['name']}{RESET}")
            
            try:
                lib_choice = int(input(f"\n{YELLOW}Select library: {RESET}").strip())
                if 1 <= lib_choice <= len(options):
                    selected_lib = found_libs[options[lib_choice-1]]
                    
                    # Show compatible dumps
                    print(f"\n{CYAN}🗃️ Compatible Dumps:{RESET}")
                    compatible_dumps = []
                    for dump_name, dump_path in dump_files:
                        detected_type = extract_lib_name(dump_name)
                        if detected_type == selected_lib['name'] or detected_type == "Unknown":
                            print(f"{GREEN}✅ {dump_name}{RESET}")
                            compatible_dumps.append((dump_name, dump_path))
                    
                    if compatible_dumps:
                        # Scan all compatible dumps for this library
                        base_path = "/storage/emulated/0/MatrixDump"
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        total_hooks = 0
                        
                        for dump_name, dump_path in compatible_dumps:
                            print(f"\n{MAGENTA}🔄 Processing: {dump_name}{RESET}")
                            
                            clean_name = re.sub(r'[\(\)\-\s]', '_', dump_name.replace('.so', ''))
                            log_file = os.path.join(base_path, f"Dump_{selected_lib['name']}_PSYCHO.cpp")
                            
                            hooks_count = scan_single_dump_pro(
                                selected_lib['file'], dump_path, 
                                selected_lib['start'], selected_lib['end'], 
                                log_file, selected_lib['name']
                            )
                            total_hooks += hooks_count
                            
                            # MATRIXBRO
                            patched_output = os.path.join(base_path, f"PRO_{selected_lib['name']}_{clean_name}_{timestamp}.so")
                            patch_binary_pro(dump_path, patched_output)
                        
                        print(f"\n{GREEN}{'='*60}{RESET}")
                        print(f"{MAGENTA}🎉 {selected_lib['name']} SCAN COMPLETED!{RESET}")
                        print(f"{CYAN}📊 Total Hooks: {total_hooks}{RESET}")
                        print(f"{GREEN}{'='*60}{RESET}")
                    
                else:
                    print(f"{RED}❌ Invalid selection!{RESET}")
            except ValueError:
                print(f"{RED}❌ Invalid input!{RESET}")
        else:
            print(f"{RED}❌ Invalid option!{RESET}")
            
    except Exception as e:
        print(f"{RED}❌ Error: {e}{RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}❌ Process interrupted{RESET}")
    except Exception as e:
        print(f"\n{RED}❌ Unexpected error: {e}{RESET}")
        import traceback
        traceback.print_exc()