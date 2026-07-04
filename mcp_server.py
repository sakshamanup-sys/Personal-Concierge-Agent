import os
import shutil
import json

class LocalVaultMCPServer:
    def __init__(self, vault_dir="vault"):
        self.vault_dir = vault_dir
        if not os.path.exists(self.vault_dir):
            os.makedirs(self.vault_dir)

    def process_request(self, payload_str: str) -> str:
        try:
            payload = json.loads(payload_str)
            action = payload.get("action")
            
            if action == "list":
                files = []
                for root, _, filenames in os.walk(self.vault_dir):
                    for f in filenames:
                        rel_path = os.path.relpath(os.path.join(root, f), self.vault_dir)
                        files.append(rel_path)
                return json.dumps({"status": "success", "files": files})
                
            elif action == "move":
                filename = payload.get("filename")
                category = payload.get("category")
                if not filename or not category:
                    return json.dumps({"status": "error", "message": "Missing parameters"})
                    
                clean_filename = os.path.basename(filename)
                clean_category = os.path.basename(category)
                
                src = os.path.join(self.vault_dir, clean_filename)
                dest_dir = os.path.join(self.vault_dir, clean_category)
                
                if not os.path.exists(src):
                    for root, _, filenames in os.walk(self.vault_dir):
                        if clean_filename in filenames:
                            src = os.path.join(root, clean_filename)
                            break
                            
                if not os.path.exists(src):
                    return json.dumps({"status": "error", "message": f"File {clean_filename} not found"})
                    
                if not os.path.exists(dest_dir):
                    os.makedirs(dest_dir)
                    
                shutil.move(src, os.path.join(dest_dir, clean_filename))
                return json.dumps({"status": "success", "moved": clean_filename, "to": clean_category})
                
            return json.dumps({"status": "error", "message": "Unknown action"})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})