import os
import hashlib
import json
import base64
from datetime import datetime
from urllib.parse import urlparse, parse_qs, unquote

class ConfigCombiner:
    def __init__(self):
        self.categories = [
            'vmess', 'vless', 'trojan', 'ss',
            'hysteria2', 'hysteria', 'tuic',
            'wireguard', 'other'
        ]
        
    
    def decode_vmess(self, config_str):
        try:
            base64_part = config_str[8:]
            if len(base64_part) % 4 != 0:
                base64_part += '=' * (4 - len(base64_part) % 4)
            return json.loads(base64.b64decode(base64_part).decode('utf-8'))
        except:
            return None
    
    def normalize_config(self, config):
        if isinstance(config, dict):
            return config
        if config.startswith("vmess://"):
            vm = self.decode_vmess(config)
            if vm:
                vm.pop("ps", None)
                return vm
            return None
        try:
            p = urlparse(config)
            result = {
                "scheme": p.scheme,
                "server": p.hostname or "",
                "port": p.port or 0,
                "user": unquote(p.username or ""),
                "path": unquote(p.path or "")
            }
            query = parse_qs(p.query)
            for k in sorted(query):
                result[k] = query[k][0]
            return result
        except:
            return None
    
    def build_unique_key(self, obj):
        if not obj:
            return ""
        proto = obj.get("scheme") or "vmess"
        if proto == "vmess":
            fields = [
                obj.get("add",""),
                str(obj.get("port","")),
                obj.get("id",""),
                obj.get("net",""),
                obj.get("host",""),
                obj.get("path",""),
                obj.get("tls",""),
                obj.get("sni","")
            ]
        elif proto == "vless":
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("security",""),
                obj.get("type",""),
                obj.get("host",""),
                obj.get("path",""),
                obj.get("sni",""),
                obj.get("flow","")
            ]
        elif proto == "trojan":
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("security",""),
                obj.get("type",""),
                obj.get("host",""),
                obj.get("path",""),
                obj.get("sni","")
            ]
        elif proto == "ss":
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("method","")
            ]
        elif proto in ("hysteria2","hy2"):
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("obfs-password",""),
                obj.get("sni","")
            ]
        elif proto == "tuic":
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("congestion_control",""),
                obj.get("sni","")
            ]
        elif proto == "wireguard":
            fields = [
                obj.get("server",""),
                str(obj.get("port","")),
                obj.get("user",""),
                obj.get("key",""),
                obj.get("address","")
            ]
        else:
            fields = sorted(obj.items())
        return json.dumps(fields, sort_keys=True, ensure_ascii=False)
    
    def read_configs(self, filepath):
        if not os.path.exists(filepath):
            return []
        
        configs = []
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    configs.append(line)
        
        return configs
    
    def deduplicate(self, configs):
        unique_configs = []
        seen_hashes = set()
        
        for config in configs:
            obj = self.normalize_config(config)
            if obj is None:
                config_hash = hashlib.md5(config.encode()).hexdigest()
            else:
                key = self.build_unique_key(obj)
                config_hash = hashlib.md5(key.encode()).hexdigest()
            
            if config_hash not in seen_hashes:
                seen_hashes.add(config_hash)
                unique_configs.append(config)
        
        return unique_configs
    
    def write_config_file(self, filepath, title, configs, count, timestamp, telegram_count=0, github_count=0):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        content = f"# {title}\n"
        content += f"# Updated: {timestamp}\n"
        content += f"# Count: {count}\n"
        if telegram_count > 0 or github_count > 0:
            content += f"# Sources: Telegram ({telegram_count}) + GitHub ({github_count})\n"
        content += "\n"
        content += "\n".join(configs)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def generate_all_outputs(self, configs_list, source_name, base_path, timestamp):
        all_configs = {}
        for category in self.categories:
            if source_name == "combined":
                configs = configs_list.get(category, [])
            else:
                configs = self.read_configs(f"configs.txt/{source_name}/{category}.txt")
            unique_configs = self.deduplicate(configs)
            category_dir = os.path.join(base_path, category)
            os.makedirs(category_dir, exist_ok=True)
            for filename in os.listdir(category_dir):
                if filename.endswith(".txt") and filename[:-4].isdigit():
                    os.remove(os.path.join(category_dir, filename))
            self.write_config_file(
                os.path.join(category_dir, "ALL.txt"),
                f"{source_name.upper()} - ALL - {category.upper()}",
                unique_configs,
                len(unique_configs),
                timestamp
            )
            if unique_configs:
                all_configs[category] = unique_configs
        all_dir = os.path.join(base_path, "ALL")
        os.makedirs(all_dir, exist_ok=True)
        for filename in os.listdir(all_dir):
            if filename.endswith(".txt") and filename[:-4].isdigit():
                os.remove(os.path.join(all_dir, filename))
        flattened = self.deduplicate([
            config
            for configs in all_configs.values()
            for config in configs
        ])
        self.write_config_file(
            os.path.join(all_dir, "ALL.txt"),
            f"{source_name.upper()} - ALL - ALL",
            flattened,
            len(flattened),
            timestamp
        )

    def combine(self):
        os.makedirs('configs.txt/combined', exist_ok=True)
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        all_combined_dict = {}
        all_combined_list = []
        
        for category in self.categories:
            telegram_configs = self.read_configs(f'configs.txt/telegram/{category}.txt')
            github_configs = self.read_configs(f'configs.txt/github/{category}.txt')
            
            combined_configs = telegram_configs + github_configs
            unique_configs = self.deduplicate(combined_configs)
            
            if unique_configs:
                filename = f"configs.txt/combined/{category}.txt"
                title = f"Combined {category.upper()} Configurations"
                self.write_config_file(filename, title, unique_configs, len(unique_configs), timestamp, len(telegram_configs), len(github_configs))
                all_combined_dict[category] = unique_configs
                all_combined_list.extend(unique_configs)
        
        if all_combined_list:
            all_unique = self.deduplicate(all_combined_list)
            filename = "configs.txt/combined/all.txt"
            title = "All Combined Configurations"
            self.write_config_file(filename, title, all_unique, len(all_unique), timestamp)
        
        all_telegram = self.read_configs('configs.txt/telegram/all.txt')
        all_github = self.read_configs('configs.txt/github/all.txt')
        
        total_telegram = len(all_telegram)
        total_github = len(all_github)
        total_combined = len(self.deduplicate(all_combined_list))
        
        print("=" * 60)
        print("CONFIG COMBINER")
        print("=" * 60)
        print(f"Telegram configs: {total_telegram}")
        print(f"GitHub configs: {total_github}")
        print(f"Combined unique configs: {total_combined}")
        print("\n📁 Files created in configs.txt/combined/:")
        
        for category in self.categories:
            filepath = f'configs.txt/combined/{category}.txt'
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    lines = [line for line in f if line.strip() and not line.startswith('#')]
                print(f"  {category}.txt: {len(lines)} configs")
        
        all_filepath = 'configs.txt/combined/all.txt'
        if os.path.exists(all_filepath):
            with open(all_filepath, 'r', encoding='utf-8') as f:
                lines = [line for line in f if line.strip() and not line.startswith('#')]
            print(f"  all.txt: {len(lines)} configs")
        
        print("=" * 60)
        
        self.generate_all_outputs(all_combined_dict, "combined", "configs.txt/combined", timestamp)
        self.generate_all_outputs({}, "telegram", "configs.txt/telegram", timestamp)
        self.generate_all_outputs({}, "github", "configs.txt/github", timestamp)
        
        for source in ["combined", "telegram", "github"]:
            base_dir = f"configs.txt/{source}"
            for category in self.categories:
                category_root = os.path.join(base_dir, f"{category}.txt")
                if os.path.exists(category_root) and os.path.isfile(category_root):
                    os.remove(category_root)
            all_root = os.path.join(base_dir, "all.txt")
            if os.path.exists(all_root) and os.path.isfile(all_root):
                os.remove(all_root)
        
        print("\n" + "=" * 60)
        print("COMPLETE CONFIGURATION OUTPUTS GENERATED")
        print("=" * 60)
        
        for source in ["combined", "telegram", "github"]:
            print(f"\\n📁 {source.upper()}/:")
            base_dir = f"configs.txt/{source}"
            for category in self.categories:
                filepath = os.path.join(base_dir, category, "ALL.txt")
                if os.path.isfile(filepath):
                    print(f"  {category}/ALL.txt")
            all_filepath = os.path.join(base_dir, "ALL", "ALL.txt")
            if os.path.isfile(all_filepath):
                print("  ALL/ALL.txt")
        
        print("\n" + "=" * 60)
        return all_combined_list

def main():
    combiner = ConfigCombiner()
    combiner.combine()

if __name__ == "__main__":
    main()
