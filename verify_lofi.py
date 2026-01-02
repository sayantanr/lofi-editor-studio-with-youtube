import os
import sys
import django
import ffmpeg

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lofi_editor.settings')
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg"
django.setup()

from converter.services import AudioProcessor

def verify():
    print("Starting Verification...")
    
    input_file = "test_tone.mp3"
    output_file = "test_lofi.mp3"
    
    # 1. Generate Test Tone
    print(f"Generating {input_file}...")
    try:
        (
            ffmpeg
            .input('sine=frequency=1000:duration=5', f='lavfi')
            .output(input_file)
            .overwrite_output()
            .run(capture_stdout=True, capture_stderr=True)
        )
        print("Test file generated.")
    except ffmpeg.Error as e:
        print("Failed to generate test file. Is FFmpeg installed?")
        print(e.stderr.decode('utf8'))
        return

    # 2. Apply Effects (Mega-Mixer Test)
    print("Applying Mega-Mixer Lofi Effects...")
    params = {
        'speed': 0.9, 
        'pitch': -200, 
        'volume': 1.2,
        'noise': {'pink': 0.1},
        'eq_bands': [
            {'f': 200, 'g': 5, 'w': 1},
            {'f': 4000, 'g': -10, 'w': 1}
        ],
        'flutter_layers': [
            {'f': 5, 'd': 0.1},
            {'f': 8, 'd': 0.05}
        ]
    }
    
    success = AudioProcessor.apply_lofi_effects(input_file, output_file, params)
    
    if success and os.path.exists(output_file):
        size = os.path.getsize(output_file)
        print(f"Success! Output generated at {output_file} ({size} bytes).")
        print("Verification PASSED.")
    else:
        print("Verification FAILED.")

if __name__ == "__main__":
    verify()
