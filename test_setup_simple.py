import sys
import os

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # Test importing our modules
    from models import init_db
    from data_processor import generate_sample_data
    from ai_models_simple import CostForecaster, AnomalyDetector, Optimizer
    
    print("✅ All modules imported successfully!")
    
    # Test database initialization
    init_db()
    print("✅ Database initialized successfully!")
    
    # Test data generation
    sample_data = generate_sample_data(days=10)
    print(f"✅ Sample data generated with {len(sample_data)} records!")
    
    # Test AI models
    forecaster = CostForecaster()
    print("✅ CostForecaster initialized!")
    
    detector = AnomalyDetector()
    print("✅ AnomalyDetector initialized!")
    
    optimizer = Optimizer()
    print("✅ Optimizer initialized!")
    
    print("\n🎉 CloudSage MVP setup is working correctly!")
    print("\nTo run the full application:")
    print("1. Start the backend: python main.py")
    print("2. In another terminal: streamlit run dashboard.py")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()