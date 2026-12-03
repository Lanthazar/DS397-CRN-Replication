#!/bin/bash
python main.py --system menten --problem LS --noise_study 0 --degree 2 --nexpt 6 --dt 0.01 --stlsq_threshold 0.01 --stlsq_alpha 0 --seed 20 --max_workers 1 --dir menten_clean
