# BLENDER ADDON GUIDE
## Which Addon Should I Use?

# BLENDER ADDON GUIDE - WHICH ONE TO USE?

## 🎯 **THE ONLY ADDON YOU NEED:**

### 📁 **`INSTALL_THIS_ADDON.py`** ⭐
- **This is THE addon to install in Blender**
- **Version:** 2.0 - Stability Release  
- **Status:** ✅ TESTED & STABLE
- **Features:** Basic operations with crash prevention
- **Installation Name in Blender:** "Blender MCP Enhanced - Stability"

---

## �️ **Other Files (DON'T USE):**

### Development Files:
- `blender_mcp_addon_STABLE.py` - Same as above (dev copy)
- `enhanced_addon_stability.py` - Same as above (original)
- `install_stability_addon.py` - Installation helper script

### Old Versions (Moved to `old_addons/` folder):
- All the crashed/unstable versions are now in the old_addons folder

---

## 📦 **INSTALLATION - STEP BY STEP**

### 1. Install the Addon:
```
File to install: INSTALL_THIS_ADDON.py
```

### 2. In Blender:
1. Open Blender 4.5
2. Edit → Preferences → Add-ons
3. Click "Install..." button
4. Navigate to your blender-open-mcp folder
5. Select `INSTALL_THIS_ADDON.py`
6. Click "Install Add-on"
7. ✅ Enable "Blender MCP Enhanced - Stability" checkbox

### 3. Start the Socket:
1. In 3D Viewport, press `N` key (open sidebar)
2. Click "MCP Panel" tab
3. Click "Start MCP Socket Listener"
4. Should show "Socket listening on port 9876"

### 4. Test Stability:
```bash
python quick_stability_check.py
```

### Verification:
```bash
# Quick check
python quick_stability_check.py

# Full test  
python test_comprehensive_stability.py
```

---

## 🚨 IMPORTANT NOTES

- **NEVER install multiple MCP addons at once**
- **Disable old versions before installing new ones**
- **The stable version prioritizes reliability over features**
- **If you need more features, test them carefully first**

---

## 🔧 TROUBLESHOOTING

### If Blender Crashes:
1. Restart Blender
2. Disable all MCP addons
3. Install only `blender_mcp_addon_STABLE.py`
4. Run stability tests

### If Features Missing:
- The stable version has basic features only
- This prevents crashes during normal work
- Advanced features can be added later after stability testing

### Need Help?
- Check installation was successful
- Verify addon is enabled in preferences  
- Run `python quick_stability_check.py`
- Check Blender console for errors
