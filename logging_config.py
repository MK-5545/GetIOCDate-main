# logging_config.py
import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logging(log_file='device_request.log', max_bytes=10*1024*1024, backup_count=5):
    """
    配置项目的日志系统。

    日志级别: 
    - INFO 及以上级别的日志输出到控制台 (Console)
    - DEBUG 及以上级别的日志输出到轮转文件 (Rotating File)
    """
    
    # 确保日志目录存在 (如果需要)
    # log_dir = 'logs'
    # if not os.path.exists(log_dir):
    #     os.makedirs(log_dir)
    # log_path = os.path.join(log_dir, log_file)
    
    # 基础配置
    log_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG) # 设置最低捕获级别为 DEBUG

    # 1. 控制台 Handler (输出 INFO 及以上级别)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(log_formatter)
    console_handler.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)

    # 2. 文件 Handler (使用 RotatingFileHandler 实现日志文件轮转)
    # maxBytes=10MB, backupCount=5 (保留 5 个旧文件)
    file_handler = RotatingFileHandler(
        log_file, 
        maxBytes=max_bytes, 
        backupCount=backup_count, 
        encoding='utf-8'
    )
    file_handler.setFormatter(log_formatter)
    file_handler.setLevel(logging.DEBUG) # 文件输出 DEBUG 及以上级别
    root_logger.addHandler(file_handler)

    logging.info("日志系统配置完成。")

if __name__ == '__main__':
    setup_logging()
    logging.debug("这是一个调试信息。")
    logging.info("这是一个普通信息。")
    logging.warning("这是一个警告信息。")