"""Quick configuration validation script."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def validate_config():
    """Validate that configuration can be loaded."""
    try:
        from app.core.config import settings
        
        print("✅ Configuration loaded successfully!")
        print(f"   Project: {settings.PROJECT_NAME}")
        print(f"   Version: {settings.VERSION}")
        print(f"   Environment: {settings.ENVIRONMENT}")
        print(f"   Database URL: {str(settings.DATABASE_URL)[:30]}...")
        print(f"   Redis URL: {str(settings.REDIS_URL)[:30]}...")
        print(f"   CORS Origins: {settings.CORS_ORIGINS}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def validate_imports():
    """Validate that all modules can be imported."""
    modules_to_test = [
        "app.core",
        "app.db.models",
        "app.schemas",
        "app.services",
        "app.utils",
        "app.rag",
        "app.agents",
        "app.api",
        "app.tasks",
    ]
    
    print("\n🔍 Testing module imports...")
    failed = []
    
    for module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"   ✅ {module_name}")
        except Exception as e:
            print(f"   ❌ {module_name}: {e}")
            failed.append((module_name, e))
    
    if failed:
        print(f"\n❌ {len(failed)} modules failed to import:")
        for module_name, error in failed:
            print(f"   - {module_name}: {error}")
        return False
    else:
        print("\n✅ All modules imported successfully!")
        return True

def validate_dependencies():
    """Check that all required packages are installed."""
    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pydantic",
        "langchain",
        "langchain_openai",
        "langgraph",
        "chromadb",
        "celery",
        "redis",
        "pytesseract",
        "fitz",  # PyMuPDF
        "cv2",   # opencv-python
        "numpy",
    ]
    
    print("\n📦 Checking dependencies...")
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies installed!")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("AI Document Intelligence Platform - Validation")
    print("=" * 60)
    
    results = []
    
    # Test configuration
    results.append(("Configuration", validate_config()))
    
    # Test dependencies
    results.append(("Dependencies", validate_dependencies()))
    
    # Test imports
    results.append(("Module Imports", validate_imports()))
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(result for _, result in results)
    
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name:20s} {status}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All validations passed! The backend is ready to run.")
        print("\nNext steps:")
        print("1. Configure .env file with your API keys")
        print("2. Start services: docker-compose up -d")
        print("3. Access API docs: http://localhost:8000/api/docs")
        sys.exit(0)
    else:
        print("\n⚠️  Some validations failed. Please fix the issues above.")
        sys.exit(1)
