import unittest
from unittest.mock import patch, Mock
import json
import logging

from energy_api_client import EnergyAPIClient, ActiveRequestParsed, Device, Probe


SAMPLE_JSON = {
  "msg": "success",
  "code": 0,
  "data": {
    "deviceProbeInfoVO": {
      "records": [
        {
          "device": {
            "id": 1750114020,
            "uuid": 1750114020,
            "parent": 0,
            "type": "GenericDevice",
            "name": "B1-C2-3-00221841-NL",
            "caption": "B1-C2-3-00221841-能量表",
            "enabled": 1,
            "state": 0,
            "healthIndex": "100",
            "removed": 0,
            "showInClient": 1,
            "createTime": "2025-01-14 18:21:54"
          },
          "probeList": [
            {"id": 1750165761, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-SSLL", "caption": "瞬时流量", "probeCode": "probe_nlb_s", "state": 0, "value": "1.1", "removed": 0, "updateTime": "2025-12-16 10:40:38"},
            {"id": 1750166218, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-SSLK", "caption": "瞬时冷量", "probeCode": "probe_nlb_c", "state": 0, "value": "0", "removed": 0, "updateTime": "2025-12-16 10:40:38"},
            {"id": 1750166640, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-SUMLL", "caption": "累计流量", "probeCode": "probe_nlb_s", "state": 0, "value": "11205", "removed": 0, "updateTime": "2025-12-16 10:40:38"},
            {"id": 1750167026, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-HSWD", "caption": "回水温度", "probeCode": "probe_nlb_T2", "state": 0, "value": "37.4", "removed": 0, "updateTime": "2025-12-16 10:40:38"},
            {"id": 1750167450, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-SSRL", "caption": "瞬时热量", "probeCode": "probe_nlb_Q", "state": 0, "value": "1", "removed": 0, "updateTime": "2025-12-16 10:40:39"},
            {"id": 1750167870, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-LJLL", "caption": "累计冷量", "probeCode": "probe_nlb_c", "state": 0, "value": "21.4", "removed": 0, "updateTime": "2025-12-16 10:40:39"},
            {"id": 1750168226, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-SUMRL", "caption": "累计热量", "probeCode": "probe_nlb_Q", "state": 0, "value": "16.1", "removed": 0, "updateTime": "2025-12-16 10:40:39"},
            {"id": 1750168576, "deviceId": 1750114020, "name": "B1-C2-3-00221841-NL-JSWD", "caption": "进水温度", "probeCode": "probe_nlb_T1", "state": 0, "value": "38.1", "removed": 0, "updateTime": "2025-12-16 10:40:39"}
          ],
          "deviceCodes": "nlb",
          "deviceCodesName": "能量表",
          "deviceSpaceCodes": "space_GH_-2",
          "deviceSpaceCodesName": "主楼B1"
        }
      ]
    }
  }
}


class TestActiveRequestParsing(unittest.TestCase):
    @patch('energy_api_client.requests.get')
    def test_nlb_parsing(self, mock_get):
        # prepare mock response
        m = Mock()
        m.raise_for_status = Mock()
        m.json = Mock(return_value=SAMPLE_JSON)
        mock_get.return_value = m

        # minimal config and logger
        config = {
            'api': {'base_url': 'http://127.0.0.1:8000'},
            'auth': {'username': 'u', 'password': 'p'},
            'request': {'timeout': 5},
            'device_server': {'base_url': 'http://127.0.0.1:8081/device-server/device/probe', 'active_endpoint': 'activeRequest'}
        }
        logger = logging.getLogger('test')
        logger.setLevel(logging.DEBUG)

        client = EnergyAPIClient(config, logger)

        res = client.active_request('nlb')
        self.assertIsInstance(res, dict)
        parsed = res.get('parsed')
        self.assertIsNotNone(parsed)
        self.assertIsInstance(parsed, ActiveRequestParsed)

        # devices should be parsed
        self.assertEqual(len(parsed.devices), 1)
        dev = parsed.devices[0]
        self.assertEqual(dev.id, 1750114020)
        # check probes count
        self.assertEqual(len(dev.probes), 8)

        # find a probe by probeCode and check value
        codes = {}
        for p in dev.probes:
          codes.setdefault(p.probeCode, []).append(p)
        self.assertIn('probe_nlb_s', codes)
        # ensure one of the probe_nlb_s probes has value '1.1'
        self.assertTrue(any(p.value == '1.1' for p in codes['probe_nlb_s']))
        self.assertTrue(any(p.value == '38.1' for p in codes.get('probe_nlb_T1', [])))


if __name__ == '__main__':
    unittest.main()
