import torch

def test_env():
    print("Testing environment...")
    if torch.cuda.is_available():
        device = torch.device("cuda")
        print("CUDA is available!")
    else:
        device = torch.device("cpu")
        print("CUDA is not available, using CPU.")

    tensor = torch.rand(3, 3).to(device)
    print(f"Random tensor on {device}:\n{tensor}")
    print("Success: Environment works!")

if __name__ == "__main__":
    test_env()
