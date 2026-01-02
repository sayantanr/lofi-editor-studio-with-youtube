from django.shortcuts import render, redirect
from .models import MediaFile
from django.conf import settings
from .services import AudioProcessor
import os

def index(request):
    latest_file = MediaFile.objects.last()
    return render(request, 'editor.html', {'file': latest_file})

def upload_file(request):
    if request.method == 'POST':
        # Check for URL upload
        url = request.POST.get('url')
        if url:
             output_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
             os.makedirs(output_dir, exist_ok=True)
             
             file_path = AudioProcessor.download_from_url(url, output_dir)
             if file_path:
                 # path relative to media root
                 rel_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
                 
                 # Create MediaFile
                 mf = MediaFile.objects.create(file=rel_path, file_type='audio')
                 return redirect('index')
        
        # Check for File upload
        elif request.FILES.get('file'):
            file_obj = request.FILES['file']
            ftype = 'audio'
            if file_obj.name.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
                ftype = 'video'
                
            mf = MediaFile.objects.create(file=file_obj, file_type=ftype)
            
            # Auto-extract if video
            if ftype == 'video':
                output_name = f"{os.path.splitext(file_obj.name)[0]}_audio.mp3"
                output_dir = os.path.join(settings.MEDIA_ROOT, 'processed')
                os.makedirs(output_dir, exist_ok=True)
                output_path = os.path.join(output_dir, output_name)
                
                if AudioProcessor.extract_audio(mf.file.path, output_path):
                    mf.processed_file = f"processed/{output_name}"
                    mf.save()
                
            return redirect('index')
    return redirect('index')

def process_file(request, file_id):
    if request.method == 'POST':
        params = {}
        
        # Check for preset
        preset_name = request.POST.get('preset')
        if preset_name == 'study':
            params = {'speed': 0.85, 'low_pass': 3000}
        elif preset_name == 'late_night':
             params = {'speed': 0.70, 'low_pass': 800}
        elif preset_name == 'vinyl':
             params = {'speed': 0.90, 'low_pass': 2000} # Logic for crackle pending in engine
        elif preset_name == 'vapor':
             params = {'speed': 0.60, 'low_pass': 4000}
        
        # Manual override (if slider inputs existed)
        if not params:
            try:
                # Basic
                speed = float(request.POST.get('speed', 100)) / 100.0
                volume = float(request.POST.get('volume', 100)) / 100.0
                pitch = int(request.POST.get('pitch', 0))
                
                params = {
                    'speed': speed,
                    'volume': volume,
                    'pitch': pitch,
                    'eq_bands': [],
                    'noise': {},
                    'flutter_layers': []
                }
                
                # Parse 10 EQ Bands
                for i in range(1, 11):
                    gain = float(request.POST.get(f'eq_gain_{i}', 0))
                    freq = float(request.POST.get(f'eq_freq_{i}', 1000))
                    width = float(request.POST.get(f'eq_q_{i}', 1))
                    if gain != 0: # Only add active bands
                         params['eq_bands'].append({'f': freq, 'g': gain, 'w': width})
                
                # Parse Noise
                if float(request.POST.get('noise_pink', 0)) > 0:
                     params['noise']['pink'] = float(request.POST.get('noise_pink')) / 100.0
                if float(request.POST.get('noise_brown', 0)) > 0:
                     params['noise']['brown'] = float(request.POST.get('noise_brown')) / 100.0
                if float(request.POST.get('noise_white', 0)) > 0:
                     params['noise']['white'] = float(request.POST.get('noise_white')) / 100.0
                
                # Parse Tape Layers (Flutter/Wow)
                for i in range(1, 6):
                     f_depth = float(request.POST.get(f'flutter_depth_{i}', 0))
                     if f_depth > 0:
                         rate = float(request.POST.get(f'flutter_rate_{i}', 5))
                         params['flutter_layers'].append({'f': rate, 'd': f_depth/20.0}) # Normalize depth
            except (ValueError, TypeError):
                # Fallback
                params = {'speed': 1.0}

        mf = MediaFile.objects.get(id=file_id)
        # Always start from original file to avoid degradation? 
        # Or start from processed if we want additive? 
        # Let's start from original for presets to be deterministic.
        input_path = mf.file.path
        if mf.file_type == 'video' and mf.processed_file:
             # If video, use the extracted audio if available (which is stored in processed_file initially)
             # But wait, if we already applied lofi, processed_file is lofi.
             # We need a clean source. 
             # For this MVP, let's just attempt to use the raw file path, AudioProcessor handles extraction internally if we point to video?
             # No, AudioProcessor.apply_lofi expects audio input usually.
             
             # Re-extraction strategy:
             # Ideally we keep a 'clean_audio' field. 
             # Hack: Use the original file. If it's video, ffmpeg can usually read audio stream from it directly for filters.
             input_path = mf.file.path
        
        output_name = f"lofi_{preset_name}_{os.path.basename(mf.file.name)}"
        if not output_name.endswith('.mp3'): output_name += ".mp3"
        
        output_dir = os.path.join(settings.MEDIA_ROOT, 'processed')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, output_name)
        
        if AudioProcessor.apply_lofi_effects(input_path, output_path, params):
             mf.processed_file = f"processed/{output_name}"
             mf.save()
             
    return redirect('index')
