def get_data_mart_kpi(var_folder, var_scheme_name):

    # ____________________________________________________________________________________________
    # Типовая авторизация по всем проектам
    import requests
    import json
    
    import cryptography
    
    import pandas as pd
    import numpy as np
    
    import xmltodict
    
    import re
    
    import warnings
    warnings.simplefilter("ignore")
    
    from functools import lru_cache
    
    import importlib
    
    import modules.api_info
    importlib.reload(modules.api_info)
    
    import datetime
    from dateutil.relativedelta import relativedelta
    
    from sqlalchemy import create_engine
    
    from modules.api_info import var_encrypt_var_app_client_id
    from modules.api_info import var_encrypt_var_app_secret
    from modules.api_info import var_encrypt_var_secret_key
    
    from modules.api_info import var_encrypt_url_sbis
    from modules.api_info import var_encrypt_url_sbis_unloading
    
    from modules.api_info import var_encrypt_var_db_user_name
    from modules.api_info import var_encrypt_var_db_user_pass
    
    from modules.api_info import var_encrypt_var_db_host
    from modules.api_info import var_encrypt_var_db_port
    
    from modules.api_info import var_encrypt_var_db_name
    from modules.api_info import var_encrypt_var_db_name_for_upl
    from modules.api_info import var_encrypt_var_db_name_for_upl
    from modules.api_info import var_encrypt_var_db_schema
    from modules.api_info import var_encryptvar_API_sbis
    from modules.api_info import var_encrypt_API_sbis_pass
    
    from modules.api_info import f_decrypt, load_key_external
    
    
    var_app_client_id = f_decrypt(var_encrypt_var_app_client_id, load_key_external()).decode("utf-8")
    var_app_secret = f_decrypt(var_encrypt_var_app_secret, load_key_external()).decode("utf-8")
    var_secret_key = f_decrypt(var_encrypt_var_secret_key, load_key_external()).decode("utf-8")
    
    url_sbis = f_decrypt(var_encrypt_url_sbis, load_key_external()).decode("utf-8")
    url_sbis_unloading = f_decrypt(var_encrypt_url_sbis_unloading, load_key_external()).decode("utf-8")
    
    var_db_user_name = f_decrypt(var_encrypt_var_db_user_name, load_key_external()).decode("utf-8")
    var_db_user_pass = f_decrypt(var_encrypt_var_db_user_pass, load_key_external()).decode("utf-8")
    
    var_db_host = f_decrypt(var_encrypt_var_db_host, load_key_external()).decode("utf-8")
    var_db_port = f_decrypt(var_encrypt_var_db_port, load_key_external()).decode("utf-8")
    
    var_db_name = f_decrypt(var_encrypt_var_db_name, load_key_external()).decode("utf-8")
    
    var_db_name_for_upl = f_decrypt(var_encrypt_var_db_name_for_upl, load_key_external()).decode("utf-8")
    
    
    var_db_schema = f_decrypt(var_encrypt_var_db_schema, load_key_external()).decode("utf-8")
    
    API_sbis = f_decrypt(var_encryptvar_API_sbis, load_key_external()).decode("utf-8")
    API_sbis_pass = f_decrypt(var_encrypt_API_sbis_pass, load_key_external()).decode("utf-8")
    
    
    
    from modules.api_info import var_encrypt_TOKEN_yandex_users, f_decrypt, load_key_external
    from modules.api_info import var_encrypt_var_login_da, var_encrypt_var_pass_da, var_encryptvar_API_sbis, var_encrypt_API_sbis_pass
    # ____________________________________________________________________________________________
    # Авторизация по API (два варианта, от пользователя и сервисной учетки)
    var_TOKEN = f_decrypt(var_encrypt_TOKEN_yandex_users, load_key_external()).decode("utf-8")
    login_da = f_decrypt(var_encrypt_var_login_da, load_key_external()).decode("utf-8")
    pass_da = f_decrypt(var_encrypt_var_pass_da, load_key_external()).decode("utf-8")
    # login_da = f_decrypt(var_encryptvar_API_sbis, load_key_external()).decode("utf-8")
    # pass_da = f_decrypt(var_encrypt_API_sbis_pass, load_key_external()).decode("utf-8")
    
    url = url_sbis
    
    API_sbis = login_da
    API_sbis_pass = pass_da
    
    # print('API_sbis', API_sbis)
    # print('API_sbis_pass', API_sbis_pass)
    
    method = "СБИС.Аутентифицировать"
    params = {
        "Параметр": {
            "Логин": API_sbis,
            "Пароль": API_sbis_pass
        }
    
    }
    parameters = {
    "jsonrpc": "2.0",
    "method": method,
    "params": params,
    "id": 0
    }
    
    response = requests.post(url, json=parameters)
    response.encoding = 'utf-8'
    # print(response.content.decode('windows-1251'))
    
    str_to_dict = json.loads(response.text)
    access_token = str_to_dict["result"]
    
    headers = {
    "X-SBISSessionID": access_token,
    "Content-Type": "application/json",
    }  
    # ____________________________________________________________________________________________

    # ---------------------------------------------
    # Высчитываем дату отчета по отчетному месяцу
    report_date = datetime.date((datetime.datetime.now().date() - relativedelta(months=1)).year, (datetime.datetime.now().date() - relativedelta(months=1)).month, 1)
    # ---------------------------------------------
    # ---------------------------------------------
    # Проверка на кол-во символов, подставка переменных в значение запроса API по признаку startDate и endDate
    if len(str(report_date.month)) == 1:
        var_report_month = '0' + str(report_date.month)
    else:
        var_report_month = str(report_date.month)
    
    if len(str(report_date.day)) == 1:
        var_report_first_day = '0' + str(report_date.day)
    else:
        var_report_first_day = str(report_date.day)
    
    if len(str((report_date + relativedelta(months=1, days=-1)).day)) == 1:
        var_report_last_day = '0' + str((report_date + relativedelta(months=1, days=-1)).day)
    else:
        var_report_last_day = str((report_date + relativedelta(months=1, days=-1)).day)
    
    # ---------------------------------------------
    # Запрос на получение всех схем 
    parameters_real = {
      "jsonrpc": "2.0",
      "method": "sabyKPI.GetSchemeList",
      "params": {
        "Params": {
          "filter": {
            "folder": var_folder,
            "startDate": f"{report_date.year}-{var_report_month}-{var_report_first_day}",
            "endDate":  f"{report_date.year}-{var_report_month}-{var_report_last_day}",
          },
          "navigation": {
            "page": 0,
            "pageSize": 100
          }
        }
      },
      "id": 0
    }
    
    url_real = url_sbis_unloading
    
    response_points = requests.post(url_real, json=parameters_real, headers=headers)
    str_to_dict_points = json.loads(response_points.text)
    
    # ---------------------------------------------
    # Перебор по циклу всех наименований схем и их uuid (внешний идентификатор)
    lst_name = []
    lst_uuid = []
    
    for i in range(len(str_to_dict_points["result"]["data"])):
        lst_name.append(str_to_dict_points["result"]["data"][i]["name"])
        lst_uuid.append(str_to_dict_points["result"]["data"][i]["uuid"])
    # ------------------------------
    # Поиск индекса на указанному наименованию
    scheme_name = var_scheme_name
    var_index_by_name = lst_name.index(scheme_name)
    # print('Индекс позиции схемы:', var_index_by_name)
    # ---------------------------------------------

    # ---------------------------------------------
    # Типоповая выборка периодов для витрин данных
    
    list_years = list(range(datetime.datetime.now().year-2, datetime.datetime.now().year+1))
    list_months = list(range(1,13))
    # ---------------------------------------------
    # Прописываем наименование стобцов и создаем пустые списки
    lst_name_col = [
        "period",
        "base",
        "extId",
        "name",
        "percent",
        "plan",
        "rate",
        "result",
        "value",
    ]
    
    lst_period = []
    lst_base = []
    lst_extId = []
    lst_name = []
    lst_percent = []
    lst_plan = []
    lst_rate = []
    lst_result = []
    lst_value = []
    # ---------------------------------------------
    # Начала цикла обработки
    for i_y in list_years:
        for i_m in list_months:
    
            # ---------------------------------------------
            # Проверка на кол-во символов, подставка переменных в значение запроса API по признаку month
            if len(str(i_m)) == 1:
                var_month = '0' + str(i_m)
            else:
                var_month = str(i_m)
            # ---------------------------------------------
            # запрос к KPI
            parameters_real = {
              "jsonrpc": "2.0",
              "method": "sabyKPI.Statistics",
              "params": {
                "Params": {
                  "filter": {
                    "scheme": lst_uuid[var_index_by_name],
                    "month": f"{i_y}-{var_month}-{'01'}",
                  },
                  "navigation": {
                    "page": 0,
                    "pageSize": 1000
                  }
                }
              },
              "id": 0
            }
            
            url_real = url_sbis_unloading
            
            response_points = requests.post(url_real, json=parameters_real, headers=headers)
            str_to_dict_points = json.loads(response_points.text)
            # ---------------------------------------------
            # Запуск цикла для заполнения DataFrame

            try:
                var_error = str_to_dict_points["error"]
            except:
                for k in range(len(str_to_dict_points["result"]["data"][0]["KPI"])):
                    temp_dict = str_to_dict_points["result"]["data"][0]["KPI"][k]
                    
                    lst_period.append(datetime.date(i_y, i_m, 1))
                    lst_base.append(temp_dict["base"])
                    lst_extId.append(temp_dict["extId"])
                    lst_name.append(temp_dict["name"])
                    lst_percent.append(temp_dict["percent"])
                    lst_plan.append(temp_dict["plan"])
                    lst_rate.append(temp_dict["rate"])
                    lst_result.append(temp_dict["result"])
                    lst_value.append(temp_dict["value"])
    
    # ---------------------------------------------
    # Создаем DataFrame
    df_data_mart = pd.DataFrame(columns=lst_name_col, data = zip(
        lst_period,
        lst_base,
        lst_extId,
        lst_name,
        lst_percent,
        lst_plan,
        lst_rate,
        lst_result,
        lst_value,  
    )).sort_values(["extId", "period"]).reset_index(drop=True)
    df_data_mart_red = df_data_mart[[
        "period",
        "name",
        "value",
    ]]
    # ---------------------------------------------
    # Создаем сводную таблицу = так нужно. 
    df_data_mart_red_pivot = df_data_mart_red.pivot(index="period", columns="name", values="value")
    df_data_mart_red_pivot["Период"] = list(df_data_mart_red_pivot[df_data_mart_red_pivot.columns.to_list()[0]].index)
    df_data_mart_red_pivot = df_data_mart_red_pivot.reset_index(drop=True)

    return df_data_mart_red_pivot