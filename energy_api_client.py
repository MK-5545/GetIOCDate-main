import requests
import yaml
import logging
import os
import time
import csv
from datetime import datetime
from logging_config import setup_logging

def load_config(config_path='config.yaml'):
    """加载 YAML 配置文件"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logging.error(f"加载配置文件失败: {e}")
        return None

def load_codes(config, codes_path='codes.txt'):
    """根据配置文件的模式动态加载设备 codes"""
    settings = config.get('settings', {})
    mode = settings.get('mode', 'all')
    
    if mode == 'custom':
        selected = settings.get('selected_codes', [])
        logging.info(f"当前模式: custom，仅请求配置的 {len(selected)} 个设备。")
        return selected

    logging.info("当前模式: all，从 codes.txt 加载全部设备代码。")
    codes = []
    if not os.path.exists(codes_path):
        logging.warning(f"找不到 {codes_path}，使用默认值 door。")
        return ['door']
        
    try:
        with open(codes_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                code_part = line.split(',')[0].strip()
                if code_part:
                    codes.append(code_part)
    except Exception as e:
        logging.error(f"读取 codes 文件失败: {e}")
        
    return codes

def save_to_csv(module_name, data_list):
    """将提取的设备和传感器数据保存为结构化 CSV 文件"""
    if not data_list:
        return
    
    # 创建保存目录
    output_dir = 'data_output'
    os.makedirs(output_dir, exist_ok=True)
    
    # 按模块和日期命名文件
    file_path = os.path.join(output_dir, f"{module_name}_{datetime.now().strftime('%Y%m%d')}.csv")
    
    # 定义表头字段
    fieldnames = [
        'request_time', 'device_id', 'device_name', 'device_caption', 
        'device_state', 'space_name', 'probe_id', 'probe_name', 
        'probe_caption', 'probe_value', 'probe_state'
    ]
    
    file_exists = os.path.isfile(file_path)
    
    try:
        with open(file_path, 'a', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerows(data_list)
        logging.info(f"[{module_name}] 成功保存 {len(data_list)} 条记录至 {file_path}")
    except Exception as e:
        logging.error(f"保存 CSV 失败: {e}")

def active_request_device_data(config, system_code):
    """执行 HTTP GET 请求并解析数据"""
    http_config = config.get('http_request', {})
    url_template = http_config.get('base_url')
    server_ip = http_config.get('server_ip')
    port = http_config.get('port')
    
    if not all([url_template, server_ip, port]):
        logging.error("配置不完整，请检查 config.yaml。")
        return

    url = url_template.format(server_ip=server_ip, port=port)
    params = {'code': system_code}

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        res_json = response.json()
        
        if res_json.get('code') == 0:
            data_content = res_json.get('data', {}).get('deviceProbeInfoVO', {})
            records = data_content.get('records', [])
            total = data_content.get('total', 0)
            
            logging.info(f"[{system_code}] 请求成功，返回设备总数: {total}")
            
            flattened_data = []
            request_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            for record in records:
                device = record.get('device', {})
                probes = record.get('probeList', [])
                space_name = record.get('deviceSpaceCodesName')
                
                # 基础设备信息
                base_info = {
                    'request_time': request_time,
                    'device_id': device.get('id'),
                    'device_name': device.get('name'),
                    'device_caption': device.get('caption'),
                    'device_state': device.get('state'),
                    'space_name': space_name
                }
                
                # 展开传感器信息（每个传感器存为一行）
                if not probes: # 如果没有传感器，至少存一行设备信息
                    flattened_data.append(base_info)
                else:
                    for probe in probes:
                        row = base_info.copy()
                        row.update({
                            'probe_id': probe.get('id'),
                            'probe_name': probe.get('name'),
                            'probe_caption': probe.get('caption'),
                            'probe_value': probe.get('value'),
                            'probe_state': probe.get('state')
                        })
                        flattened_data.append(row)
            
            # 保存数据
            save_to_csv(system_code, flattened_data)
            
        else:
            logging.error(f"[{system_code}] 业务错误: {res_json.get('msg')}")
    except Exception as e:
        logging.error(f"[{system_code}] 请求异常: {e}")

if __name__ == '__main__':
    # 1. 初始化日志系统
    setup_logging()
    
    # 2. 加载配置
    config_data = load_config()
    
    if config_data:
        # 3. 获取需要请求的任务列表 (根据 settings.mode 判断是从 yaml 还是 txt 读取)
        codes_to_request = load_codes(config_data)

        # 4. 循环遍历 codes 列表
        if codes_to_request:
            for code in codes_to_request:
                active_request_device_data(config_data, code)
                # 延时 1 秒，防止短时间内对服务器产生过大压力
                time.sleep(1)
        else:
            logging.warning("没有需要请求的设备代码。")