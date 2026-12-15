"""Import only the nine local sounds and the detached hull."""
from pathlib import Path
import json, unreal as u
exec(Path(__file__).with_name('fbx.py').read_text().replace('combine_meshes=True','vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True'))
assets = u.EditorAssetLibrary
folder = '/Game/Fab/V5/Ses/'
effects = json.loads(Path(root, 'Kaynak/Sesler/efekt/efektler.json').read_text())['efektler']
for name, _, duration, loop in effects:
    if name not in 'sehir_ugultu sehir_trafik_uzak liman_uzak vapur_motor vapur_seyir otobus_gecis uzak_korna uzak_siren motosiklet_gecis'.split():
        continue
    path = folder + name
    if not assets.does_asset_exist(path):
        wav = Path(root, 'work/v5/audio', name+'.wav')
        tools.import_asset_tasks([setp(u.AssetImportTask(), filename=str(wav), destination_path=folder.rstrip('/'), automated=True, save=True)])
    sound = assets.load_asset(path)
    assert isinstance(sound, u.SoundWave)
    setp(sound, looping=loop)
    if loop:
        setp(sound, virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
    assert assets.save_loaded_asset(sound, False)
    u.log('SES9 ' + sound.get_name())
if not assets.does_asset_exist('/Game/V6/KorfezVapuru'):
    boat = fbx('Source/V9/KorfezVapuru.fbx', '/Game/V6')
    boat.set_material(0, assets.load_asset('/Game/Sokak/Kumas'))
    assert assets.save_loaded_asset(boat, False)
