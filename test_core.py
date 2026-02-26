import sys
sys.path.insert(0, '.')
from src.data_loader import CSVDataLoader
from src.training_modules import SutureModule, KnotModule
from src.curve_generator import CurveGenerator
import os

print('Testing DataLoader...')
loader = CSVDataLoader('.')
print(f'Loaded {len(loader.data_cache)} datasets')

puncture_data = loader.get_puncture_data('皮肤')
print(f'Puncture data shape: {puncture_data.shape}')
print(f'Puncture force at 0.5mm: {loader.get_puncture_force("皮肤", 0.5):.3f}N')

print('\nTesting SutureModule...')
suture = SutureModule(loader, '皮肤', 1)
suture.start()
suture.add_stitch(2.5, 0.5, 1.0)
suture.add_stitch(3.0, 0.6, 2.0)
suture.add_stitch(2.8, 0.55, 3.0)
print(f'Uniformity: {suture.uniformity_score:.3f}')
print(f'Damage rate: {suture.damage_rate:.3f}')

print('\nTesting CurveGenerator...')
curve_gen = CurveGenerator('output/curves')
path = curve_gen.save_puncture_curve(puncture_data, '皮肤')
print(f'Curve saved to: {path}')
print('\nAll tests passed!')
