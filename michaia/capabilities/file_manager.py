"""
File Manager for Michaia
"""
import os
import shutil
import glob
from typing import Dict, List
from pathlib import Path

class FileManager:
    """Handles file operations"""
    
    @staticmethod
    def search_files(query: str, search_path: str = None, max_results: int = 20) -> Dict[str, any]:
        """Search for files"""
        try:
            if not search_path:
                search_path = str(Path.home())
            
            results = []
            query_lower = query.lower()
            
            # Search in common directories
            search_dirs = [
                search_path,
                os.path.join(search_path, "Documents"),
                os.path.join(search_path, "Downloads"),
                os.path.join(search_path, "Desktop"),
            ]
            
            for search_dir in search_dirs:
                if not os.path.exists(search_dir):
                    continue
                
                try:
                    for root, dirs, files in os.walk(search_dir):
                        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['AppData', 'System32']]
                        
                        for file in files:
                            if query_lower in file.lower():
                                full_path = os.path.join(root, file)
                                results.append({
                                    "name": file,
                                    "path": full_path,
                                    "size": os.path.getsize(full_path)
                                })
                                
                                if len(results) >= max_results:
                                    break
                        
                        if len(results) >= max_results:
                            break
                except PermissionError:
                    continue
            
            return {
                "success": True,
                "results": results,
                "count": len(results)
            }
        
        except Exception as e:
            return {"success": False, "message": f"Search failed: {str(e)}"}
    
    @staticmethod
    def open_file(filepath: str) -> Dict[str, any]:
        """Open a file with default application"""
        try:
            if os.path.exists(filepath):
                os.startfile(filepath)
                return {"success": True, "message": f"Opened {os.path.basename(filepath)}"}
            else:
                return {"success": False, "message": f"File not found: {filepath}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to open file: {str(e)}"}
    
    @staticmethod
    def create_folder(folder_path: str) -> Dict[str, any]:
        """Create a new folder"""
        try:
            if not os.path.isabs(folder_path):
                documents = os.path.join(str(Path.home()), "Documents")
                folder_path = os.path.join(documents, folder_path)
            
            os.makedirs(folder_path, exist_ok=True)
            return {"success": True, "message": f"Created folder: {folder_path}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to create folder: {str(e)}"}
    
    @staticmethod
    def open_folder(folder_name: str) -> Dict[str, any]:
        """Open a folder in File Explorer"""
        try:
            folder_name_lower = folder_name.lower().strip()
            
            # Common folder shortcuts
            shortcuts = {
                "downloads": os.path.join(str(Path.home()), "Downloads"),
                "documents": os.path.join(str(Path.home()), "Documents"),
                "desktop": os.path.join(str(Path.home()), "Desktop"),
                "pictures": os.path.join(str(Path.home()), "Pictures"),
                "videos": os.path.join(str(Path.home()), "Videos"),
                "music": os.path.join(str(Path.home()), "Music"),
            }
            
            # Check if it's a shortcut
            if folder_name_lower in shortcuts:
                folder_path = shortcuts[folder_name_lower]
            else:
                folder_path = folder_name
            
            # Open folder
            if os.path.exists(folder_path):
                os.startfile(folder_path)
                return {"success": True, "message": f"Opened {folder_name}"}
            else:
                return {"success": False, "message": f"Folder not found: {folder_name}"}
                
        except Exception as e:
            return {"success": False, "message": f"Failed to open folder: {str(e)}"}
    
    @staticmethod
    def delete_file(filepath: str) -> Dict[str, any]:
        """Delete a file"""
        try:
            if os.path.exists(filepath):
                if os.path.isfile(filepath):
                    os.remove(filepath)
                    return {"success": True, "message": f"Deleted {os.path.basename(filepath)}"}
                else:
                    return {"success": False, "message": "Path is a directory, not a file"}
            else:
                return {"success": False, "message": f"File not found: {filepath}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to delete file: {str(e)}"}
    
    @staticmethod
    def move_file(source: str, destination: str) -> Dict[str, any]:
        """Move a file"""
        try:
            if os.path.exists(source):
                shutil.move(source, destination)
                return {"success": True, "message": f"Moved {os.path.basename(source)} to {destination}"}
            else:
                return {"success": False, "message": f"Source file not found: {source}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to move file: {str(e)}"}
    
    @staticmethod
    def organize_downloads() -> Dict[str, any]:
        """Organize files in Downloads folder by type"""
        try:
            downloads = os.path.join(str(Path.home()), "Downloads")
            
            if not os.path.exists(downloads):
                return {"success": False, "message": "Downloads folder not found"}
            
            # File type categories
            categories = {
                "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
                "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx"],
                "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv"],
                "Audio": [".mp3", ".wav", ".flac", ".m4a"],
                "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
                "Executables": [".exe", ".msi"],
            }
            
            moved_count = 0
            
            for filename in os.listdir(downloads):
                filepath = os.path.join(downloads, filename)
                
                if os.path.isfile(filepath):
                    ext = os.path.splitext(filename)[1].lower()
                    
                    for category, extensions in categories.items():
                        if ext in extensions:
                            category_folder = os.path.join(downloads, category)
                            os.makedirs(category_folder, exist_ok=True)
                            
                            dest = os.path.join(category_folder, filename)
                            shutil.move(filepath, dest)
                            moved_count += 1
                            break
            
            return {
                "success": True,
                "message": f"Organized {moved_count} files in Downloads"
            }
        
        except Exception as e:
            return {"success": False, "message": f"Failed to organize downloads: {str(e)}"}
