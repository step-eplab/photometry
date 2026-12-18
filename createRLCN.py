#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Apr 26 13:54:41 2024

@author: fedora
"""

import os
import json

import numpy as np
import pandas as pd

import astropy.io.ascii as asc


'''

config_name = config_name_RI
date = '25.12.19'
dir_save = f'/home/fedora/astronomy/STEP/main/data/F5/result/{date}/'

'''
def run(config_name, date, dir_save, split_image=True):    
    with open(config_name, 'r') as file:
        configs = json.load(file)
    N_col = configs['PHOT_APERTURES'].count(',') + 1
    columns = np.concatenate(([''], '_' + np.arange(1, N_col).astype(str)))
    columns = ['']
    #############################
    date = date.replace('.','')
    
    dir_cat = dir_save + 'Cat/'
    dir_lc = dir_save + 'LC/'
    
    files = pd.Series(np.sort(os.listdir(dir_cat)))
    
    if not os.path.isdir(dir_lc):
        os.mkdir(dir_lc)
    
    #############################
    time = np.load(dir_save + 'time.npy', allow_pickle=True)
    if time[0, 1].find('.')<7:
        dt = 2400000.5
    else:
        dt = 0
    JD = np.float64(time[:,1]) + dt
    
    names = []
    for name_file in files:
        names.append(name_file[:-4])
    
    files = files[np.isin(names, time[:,0])]
    files = np.sort(files)
    
    Mag = {}
    G_inx = {}
    DFs = []
    for i in range(len(columns)):
        DFs.append(pd.DataFrame(dtype=float))
    
    if split_image:
        for file in files[:9]:
            print(file)
            name_i = file[:-4]
            name = name_i[:-2]
            cat_name = dir_cat + name_i + '.cat'
            data = asc.read(cat_name).to_pandas(index='NUMBER')
            data = data[data.MAG_APER<0]
            
            print(len(data))
            data = data.sort_values(['VECTOR_ASSOC', 'MAG_APER'], ignore_index=True)
            data = data.drop_duplicates(subset='VECTOR_ASSOC')
            G_inx = data['VECTOR_ASSOC'].values
            
            # apertures
            for i, col in enumerate(columns):
                Mag = data[f'MAG_APER{col}'].values
                
                df = pd.DataFrame(data=Mag, index=G_inx, columns=JD[time[:,0]==name], dtype=float)
                DFs[i] = pd.concat((DFs[i], df), axis=1)
    
        
    else:
        for file in files:
            print(file)
            name = file[:-4]
            cat_name = dir_cat + name + '.cat'
            data = asc.read(cat_name).to_pandas(index='NUMBER')
            
            data = data.sort_values(['VECTOR_ASSOC', 'MAG_APER'], ignore_index=True)
            data = data.drop_duplicates(subset='VECTOR_ASSOC')
            G_inx = data['VECTOR_ASSOC'].values
            
            # apertures
            for i, col in enumerate(columns):
                Mag = data[f'MAG_APER{col}'].values
                
                df = pd.DataFrame(data=Mag, index=G_inx, columns=JD[time[:,0]==name], dtype=float)
                DFs[i] = pd.concat((DFs[i], df), axis=1)
    
        for i, col in enumerate(columns):
            name_df = f'{dir_lc}LC_{date}{col}.csv'
            print(f'SAVE DataFrame {name_df}')
            
            D = DFs[i]
            D = D.replace(99, np.nan)
            D = D.dropna(axis=0, how='all')
            #D = D.loc[(len(D.columns[1:]) - D.isna().sum(axis=1))>100]
            D.to_csv(name_df, index_label='g_inx')






