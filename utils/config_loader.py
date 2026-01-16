
import yaml

def load_config(path="./configs/config.yaml"):
    """Load configuration from a YAML file."""
    
    with open(path, "r") as file:
        config = yaml.safe_load(file)
    return config

if __name__ == "__main__":
    config = load_config()
    print(config)