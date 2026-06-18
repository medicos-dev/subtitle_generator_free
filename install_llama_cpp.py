import sys
import importlib.util

def check_llama_cpp():
    print("==================================================")
    print("llama-cpp-python Optional Installation")
    print("==================================================")
    
    if importlib.util.find_spec("llama_cpp") is not None:
        print("[OK] llama-cpp-python is already installed.")
        print("AI Subtitle Enhancement is available.")
        return

    print("[MISSING] llama-cpp-python is not installed.")
    print("\nTo enable AI Subtitle Enhancement, you must install llama-cpp-python.")
    print("Because it requires a C++ compiler to build from source on some systems,")
    print("we do not install it automatically to prevent startup crashes.")
    print("\n--- HOW TO INSTALL ---")
    print("1. Open your terminal or command prompt.")
    print("2. Activate the virtual environment:")
    print("   venv\\Scripts\\activate.bat")
    print("3. Run the following command:")
    print("   pip install llama-cpp-python")
    print("\nIf you receive a CMake or C++ Compiler error during installation,")
    print("you must install Visual Studio Build Tools with 'Desktop development with C++'.")
    print("Alternatively, download a pre-built wheel (.whl) for your python version.")
    print("\nNote: The core subtitle generator will work perfectly without this.")
    print("==================================================")

if __name__ == "__main__":
    check_llama_cpp()
