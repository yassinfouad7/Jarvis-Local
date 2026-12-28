"""Windows location only. No IP lookup. Return only a coarse weather grid."""
import asyncio,json
from winrt.windows.devices.geolocation import Geolocator
async def where():
    g=Geolocator()
    result=await asyncio.wait_for(g.get_geoposition_async(),8)
    p=result.coordinate.point.position
    return {'latitude':round(p.latitude,1),'longitude':round(p.longitude,1),'name':'Current area','country_code':'','timezone':'auto'}
if __name__=='__main__':
    try:print(json.dumps(asyncio.run(where())))
    except Exception as e:print(json.dumps({'error':type(e).__name__}))

