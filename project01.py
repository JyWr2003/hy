import requests
import random
from lxml import etree
import csv
import time
from concurrent.futures import ThreadPoolExecutor

class spiderObject(object):
    def __init__(self):
        # self.maxwork = maxwork
        self.data_list = [['标题','省份', '来源平台', '业务类型', '信息类型','详情页数据内容']]
        self.api_url = "https://dps.kdlapi.com/api/getdps/?secret_id=o26zjzypt81uca0ui776&signature=4fsh6x44cgjjiyshqly1rq59blz5d30n&num=1&sep=1"
        self.proxy_ip = requests.get(self.api_url).text

    def get_random_ua(self):
        ua_list = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edge/124.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
        ]
        return random.choice(ua_list)

    def get_res1(self, page):
        """获取列表页数据"""
        import requests

        headers = {
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Access-Control-Allow-Origin': 'http://ggzy.gov.cn',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Origin': 'https://www.ggzy.gov.cn',
            'Pragma': 'no-cache',
            'Referer': 'https://www.ggzy.gov.cn/deal/dealList.html?HEADER_DEAL_TYPE=01',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'User-Agent': self.get_random_ua(),
            'X-Pass-Token': '',
            'X-Requested-With': 'XMLHttpRequest',
            'sec-ch-ua': '"Chromium";v="146", "Not-A.Brand";v="24", "Microsoft Edge";v="146"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
        }

        data = {
            'TIMEBEGIN_SHOW': '2026-03-05',
            'TIMEEND_SHOW': '2026-03-16',
            'TIMEBEGIN': '2026-03-05',
            'TIMEEND': '2026-03-16',
            'SOURCE_TYPE': '1',
            'DEAL_TIME': '02',
            'DEAL_CLASSIFY': '01',
            'isShowAll': '1',
            'PAGENUMBER': str(page),
            'FINDTXT': '',
        }

        try:
            response = requests.post('https://www.ggzy.gov.cn/information/pubTradingInfo/getTradList',
                                     headers=headers, data=data, timeout=10).json()
            # print(response["data"]["records"])
            return response["data"]["records"]
        #     return response.get('data', {}).get('records', [])
        except Exception as e:
            print(f"第 {page} 页列表请求异常: {e}")
            return []

    def get_data(self, record):
        """获取单条记录的详情内容"""
        url_suffix = record.get('url')
        if not url_suffix:
             print(["无内容"])
        headers = {
            'User-Agent': self.get_random_ua(),
            'Referer': 'https://www.ggzy.gov.cn/',
        }
        full_url = 'https://www.ggzy.gov.cn' + url_suffix
        try:
            response = requests.get(full_url, headers=headers).text
            html = etree.HTML(response)
            # 详情页解析逻辑
            id = html.xpath(r'//p[@class="p_o"]/span[1]/text()')[0]
            # print(id)
            return id
        except Exception as e:
            print(f"详情页抓取异常: {e}")
            return ["解析失败", "解析失败"]

    def bash(self, page):
        """处理某一页的所有数据"""
        records = self.get_res1(page)
        if not records:
            print(f"第 {page} 页没有获取到数据。")
            return
        for record in records:
            title = record["title"]
            provinceText = record['provinceText']
            transactionSourcesPlatformText = record['transactionSourcesPlatformText']
            if transactionSourcesPlatformText == None:
                transactionSourcesPlatformText = '无'
            businessTypeText = record['businessTypeText']
            informationTypeText = record['informationTypeText']
            # 直接把 record 传给 get_data，不再重新请求列表
            detail = self.get_data(record)
            # print(f"[{provinceText}] {detail[0][:20]}...")
            # self.data_list.append([provinceText, transactionSourcesPlatformText, businessTypeText, informationTypeText, f"标题:{detail[0]}, ID:{detail[1]}"])
            # print(title,provinceText,businessTypeText,informationTypeText,detail)
            self.data_list.append([title, provinceText, transactionSourcesPlatformText, businessTypeText,informationTypeText,detail])
        return self.data_list
    def save_to_csv(self):
        with open('公共资源数据3.csv', 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(self.data_list)
        print(f"数据采集成功，共计 {len(self.data_list) - 1} 条记录。")


if __name__ == '__main__':
    spider = spiderObject()
    # spider.get_res1(1)
    # 采集 1 到 3 页
    with ThreadPoolExecutor(max_workers=10) as executor:
        for i in range(1, 3):
            print(f"--- 正在采集第 {i} 页 ---")
            f=executor.submit(spider.bash,i)
            # spider.bash(f.result())
            # time.sleep(random.uniform(1, 2))  # 稍微停顿，保护 IP
    spider.save_to_csv()