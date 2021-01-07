#! /usr/bin/python
# -*- coding: utf-8 -*-
# @author izhangxm
# Copyright 2017 izhangxm@gmail.com. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================

import os
import re
from LoveAPP.mwordcloud.create_word_cloud import create_word_cloud
import glob
import json
from Love.settings import BASE_DIR
from datetime import datetime

def wechat_log_analyse(csv_file_full_path, force_update=False):
    if csv_file_full_path is None or (not os.path.exists(csv_file_full_path)):
        raise Exception('CSV file is not found.')

    csv_flag = os.path.basename(csv_file_full_path).split('_')[0]
    result_catch_file = os.path.join(BASE_DIR,'data', csv_flag+'_res_ana_catch.json')
    if os.path.exists(result_catch_file) and force_update is False:
        fp = open(result_catch_file,'r',encoding='utf-8')
        content = fp.read()
        if len(content)>10:
            jsos_result = json.loads(content)
            fp.close()
            return jsos_result

    res_ana = {'statistic':{'days_tmp':{}}, 'voice_duration':0,'voice_count':0,'voice_avg':0,'emoji_count':0,
               'u_send':0,'u_send_len':0,'I_send':0,'I_send_len':0,'content_lines':[],'total_count':0}
    fp = open(csv_file_full_path, 'r',encoding='utf-8')
    re_p = re.compile(r'("[\d]{10}"[\s\S]*?"[\d]{1,}"\n)')
    all_content = fp.read()
    r = re.findall(re_p, all_content)
    for line in r:
        line = line.strip().replace('\n','')
        res = line.split(r'","')
        if len(res) != 9:
            continue

        content = res[4]
        ct_type = res[-1].strip().replace('"', '')
        timestamps = int(res[0].strip().replace('"', ''))
        # _date_time = datetime.fromtimestamp(timestamps).strftime('%Y %m %d %H %M %S')
        _date_day = datetime.fromtimestamp(timestamps).strftime('%Y%m%d')
        if _date_day not in res_ana['statistic']['days_tmp'].keys():
            res_ana['statistic']['days_tmp'][_date_day] = {'voice_duration':0,'msg_count':0,
                                                           'I_send':0, 'I_send_len':0 ,'u_send':0,  'u_send_len':0 }

        if len(content)<100:
            res_ana['content_lines'].append(content)

        des = res[1]
        if des == '0':
            res_ana['I_send'] += 1
            res_ana['statistic']['days_tmp'][_date_day]['I_send'] +=1
            if ct_type == '1':
                res_ana['I_send_len'] += len(content)
                res_ana['statistic']['days_tmp'][_date_day]['I_send_len'] += len(content)
        else:
            res_ana['u_send'] += 1
            res_ana['statistic']['days_tmp'][_date_day]['u_send'] += 1
            if ct_type == '1':
                res_ana['u_send_len'] +=len(content)
                res_ana['statistic']['days_tmp'][_date_day]['u_send_len'] += len(content)


        if ct_type == '50':
            res_ana['voice_count'] += 1
            re_p = re.compile(r'<duration>([\d]+)</duration>')
            _dd = re.search(re_p, content)
            if _dd:
                res_ana['voice_duration'] += int(_dd.group(1))
                res_ana['statistic']['days_tmp'][_date_day]['voice_duration'] += int(_dd.group(1))
        elif ct_type == '47':
            res_ana['emoji_count'] += 1

        res_ana['total_count'] += 1
        res_ana['statistic']['days_tmp'][_date_day]['msg_count'] += 1

    res_ana['voice_avg'] = int( 1.0 * res_ana['voice_duration']/res_ana['voice_count'])
    res_ana['voice_hor'] = int(res_ana['voice_duration']/3600)
    fp.close()
    json.dump(res_ana, open(result_catch_file,'w+',encoding='utf-8'))

    days_statistic_dict = res_ana['statistic']['days_tmp']
    days_msg_count_list = sorted(days_statistic_dict.items(), key=lambda items: items[1]['msg_count'],reverse=True)
    days_voice_duration_list = sorted(days_statistic_dict.items(), key=lambda items: items[1]['voice_duration'], reverse=True)

    res_ana['statistic']['days_msg_count_list'] = days_msg_count_list
    res_ana['statistic']['days_voice_duration_list'] = days_voice_duration_list

    return res_ana

def word_cloud_generate(csv_file_full_path, force_update=False):
    if csv_file_full_path is None or (not os.path.exists(csv_file_full_path)):
        raise Exception('CSV file is not found.')
    res_ana = wechat_log_analyse(csv_file_full_path, force_update=force_update)
    csv_flag = os.path.basename(csv_file_full_path).split('_')[0]

    cloud_pic_dir = os.path.join(BASE_DIR,'static/wordcloud')
    if force_update:
        img_list, top_10 = create_word_cloud(res_ana['content_lines'], cloud_pic_dir,csv_flag)
        return img_list, top_10

    top_10 = []
    img_list = glob.glob(os.path.join(cloud_pic_dir,csv_flag+'_*.png'))
    if len(img_list)>0:
        img_list = [os.path.basename(x) for x in img_list]
        top_words_file = os.path.join(cloud_pic_dir, csv_flag + "_top_words_tab.txt")
        with open(top_words_file, 'r',encoding='utf-8') as fp:
            for line in fp.readlines()[:10]:
                top_10.append(line.split('\t')[0])
        return img_list, top_10
    else:
        return create_word_cloud(res_ana['content_lines'], cloud_pic_dir,csv_flag)



# 行为日志分析功能
def log_analyz(log_file_full_path):
    res_ana = {'tryed_times':0}

    return res_ana




if __name__ == '__main__':
    img_list, top_10 = word_cloud_generate(os.path.join(BASE_DIR,'data/20201231_Chat_5d49d5e5a0fa8888e12851bc36341455.csv'),force_update=True)
    print('ddd')