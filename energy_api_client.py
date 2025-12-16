import requests
import yaml
import logging
import os
import time
from logging_config import setup_logging

def load_config(config_path='config.yaml'):
    """加载 YAML 配置文件"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logging.error(f"找不到配置文件 {config_path}。")
        return None
    except yaml.YAMLError as exc:
        logging.error(f"解析 YAML 文件 {config_path} 失败: {exc}")
        return None

def load_codes(codes_path='codes.txt'):
    """
    加载设备功能 codes 文件。
    支持格式: 'code,描述' 或 仅 'code'。 
    """
    codes = []
    if not os.path.exists(codes_path):
        logging.warning(f"找不到 codes 文件 {codes_path}。使用默认 'door'。")
        return ['door']
        
    try:
        with open(codes_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 过滤空行和以 # 开头的注释
                if not line or line.startswith('#'):
                    continue
                
                # 兼容 'door,门禁设备' 格式，提取逗号前的 code 
                code_part = line.split(',')[0].strip()
                if code_part:
                    codes.append(code_part)
        logging.info(f"成功加载 {len(codes)} 个设备 Code。")
    except Exception as e:
        logging.error(f"读取 codes 文件时发生错误: {e}")
    return codes

def active_request_device_data(config, system_code):
    """
    执行 HTTP GET 请求获取设备数据 [cite: 2, 4]。
    """
    http_config = config.get('http_request', {})
    base_url_template = http_config.get('base_url')
    server_ip = http_config.get('server_ip')
    port = http_config.get('port')
    
    if not all([base_url_template, server_ip, port]):
        logging.error("配置信息不完整，请检查 config.yaml。")
        return

    # 动态构造完整的请求 URL [cite: 3]
    url = base_url_template.format(server_ip=server_ip, port=port)
    
    # 构造请求参数 [cite: 5]
    params = {'code': system_code}

    logging.info(f"发起请求 -> 模块: {system_code} | URL: {url}")
    
    try:
        # 发起 GET 请求 [cite: 4]
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status() 

        res_json = response.json()
        
        # 校验返回状态 [cite: 10, 11]
        if res_json.get('code') == 0:
            logging.info(f"[{system_code}] 数据请求成功: {res_json.get('msg')}")
            
            # 解析设备记录 [cite: 14, 225]
            data_content = res_json.get('data', {}).get('deviceProbeInfoVO', {})
            records = data_content.get('records', [])
            total = data_content.get('total', 0)
            
            logging.info(f"[{system_code}] 发现设备总数: {total}")

            for record in records:
                device = record.get('device', {})
                # 记录设备基本信息 [cite: 17, 21, 55]
                logging.debug(f"设备 ID: {device.get('id')} | 编号: {device.get('name')} | 位置: {record.get('deviceSpaceCodesName')}")
                
                # 遍历传感器列表 [cite: 30]
                probes = record.get('probeList', [])
                for probe in probes:
                    # 记录传感器状态与数值 [cite: 35, 37, 38]
                    logging.debug(f"  └─ 传感器: {probe.get('caption')} | 状态: {probe.get('state')} | 值: {probe.get('value')}")
        else:
            logging.error(f"[{system_code}] 服务器返回业务错误: {res_json.get('msg')}")

    except requests.exceptions.RequestException as e:
        logging.error(f"[{system_code}] 网络请求异常: {e}")
    except Exception as e:
        logging.error(f"[{system_code}] 处理响应时发生未知错误: {e}")

if __name__ == '__main__':
    # 1. 初始化日志系统
    setup_logging()
    
    # 2. 加载配置与 Code 列表
    config_data = load_config()
    system_codes = load_codes()

    if config_data and system_codes:
        # 3. 示例：遍历 codes 列表发起请求
        # 为了演示，这里只请求列表中的第一个 code，您可以根据需要修改为循环
        # for code in system_codes:
        #     active_request_device_data(config_data, code)
        #     time.sleep(0.5) 
        
        if 'door' in system_codes:
            active_request_device_data(config_data, 'door') # 以门禁为例 [cite: 6]
        else:
            active_request_device_data(config_data, system_codes[0])