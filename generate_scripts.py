import os
import glob
import pandas as pd
import json

def load_unit_mapping(mapping_file):
    """读取映射文件并构建 'caption' -> 'unit' 的字典"""
    unit_map = {}
    if not os.path.exists(mapping_file):
        print(f"警告: 未找到单位映射文件 {mapping_file}")
        return unit_map

    try:
        # 该 CSV 没有标准表头，因此使用 header=None
        df = pd.read_csv(mapping_file, header=None)
        
        for _, row in df.iterrows():
            # 假设第2列是 caption (索引1)，第3列是 JSON 属性 (索引2)
            if len(row) < 3:
                continue
            
            caption = str(row[1]).strip()
            json_str = row[2]
            
            try:
                # 解析 JSON 字符串提取 unit
                if isinstance(json_str, str):
                    props = json.loads(json_str)
                    unit = props.get('unit', '').strip()
                    if unit:
                        unit_map[caption] = unit
            except json.JSONDecodeError:
                continue
        
        # 特殊处理: 映射文件中是 'VOC'，但数据中是 'TVOC'
        if 'VOC' in unit_map and 'TVOC' not in unit_map:
            unit_map['TVOC'] = unit_map['VOC']
            
    except Exception as e:
        print(f"读取映射文件出错: {e}")
        
    return unit_map

def generate_scripts_with_units(input_folder='data_output', output_folder='script_file'):
    # 1. 准备环境
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    if not os.path.exists(input_folder):
        print(f"错误: 输入文件夹 '{input_folder}' 不存在。")
        return

    # 2. 加载单位映射
    mapping_file = '设备单位.xlsx - 单位.csv'
    unit_map = load_unit_mapping(mapping_file)
    print(f"已加载 {len(unit_map)} 个单位映射规则。")

    # 3. 处理 CSV 文件
    csv_files = glob.glob(os.path.join(input_folder, '*.csv'))
    
    for file_path in csv_files:
        try:
            basename = os.path.basename(file_path)
            # 生成脚本文件名 (取第一个下划线前的内容)
            script_name = os.path.splitext(basename)[0].split('_')[0]
            output_filename = os.path.join(output_folder, f"{script_name}.sql")
            
            # 读取数据
            try:
                df = pd.read_csv(file_path, dtype=str)
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, dtype=str, encoding='gbk')
            
            required_columns = ['device_id', 'device_caption', 'probe_id', 'probe_caption']
            if not all(col in df.columns for col in required_columns):
                print(f"跳过 {basename}: 缺少必要列")
                continue
            
            # 去重
            data = df[required_columns].drop_duplicates()
            
            lines = []
            for _, row in data.iterrows():
                d_cap = str(row['device_caption']).replace("'", "''")
                p_cap_raw = str(row['probe_caption']).strip()
                
                # --- 查找并追加单位 ---
                unit = unit_map.get(p_cap_raw, '')
                if unit:
                    p_cap_final = f"{p_cap_raw}({unit})"
                else:
                    p_cap_final = p_cap_raw
                
                # 转义处理
                p_cap_final = p_cap_final.replace("'", "''")
                
                sql = (f"INSERT INTO device_probe_config (device_id, device_caption, probe_id, probe_caption) "
                       f"VALUES ('{row['device_id']}', '{d_cap}', '{row['probe_id']}', '{p_cap_final}');")
                lines.append(sql)
                
            # 保存文件
            with open(output_filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
                
            print(f"成功: {basename} -> {output_filename}")
            
        except Exception as e:
            print(f"处理文件 {basename} 时出错: {e}")

if __name__ == '__main__':
    generate_scripts_with_units()