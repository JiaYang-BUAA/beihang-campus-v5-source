"""Historical search terms for Shahe's former I LOVE BUAA Square.

The school's March 2026 construction diagram identifies the square inside
the controlled area. Preserve the existing parcel, camera and name. See
evidence/observed-love.json for the photo, plan and imagery comparison.
"""
PHOTO = 'https://www.thepaper.cn/newsDetail_forward_25041175'
FENCE = ('https://news.buaa.edu.cn/__local/D/AE/27/'
         '42160A6D5E4C0611D121B92A662_771935E0_6B14C.png')


def build(s):
    # The historic sign must not add a model, destination or entrance.
    return []


def catalog(byid,add,ref,pose):
    lot = byid['SH-RES-12-17']
    ref('SH.OBS.LOVE.FENCE','北航总务部 · 学生公寓施工封闭区域图',
        FENCE,'图中大爱广场的黄点位于红线内。沙航中路东侧另标蓝园。','2026-03-10')
    ref('SH.OBS.LOVE.PHOTO','北京航空航天大学 · 71 周年校庆打卡图集',
        PHOTO,'沙河篇分别展示蓝园花海和大爱广场的白色字母、红色心形装置。照片早于施工围挡。','2023-10-24')
    lot['sourceIds'] = list(dict.fromkeys([
        'SH-FENCE','SH.OBS.LOVE.FENCE','SH.OBS.LOVE.PHOTO',*lot['sourceIds']]))
    lot['aliases'] = list(dict.fromkeys([*(lot.get('aliases') or []),
        '大爱广场旧址','大爱广场','I LOVE BUAA','I❤BUAA','I❤️BUAA']))
    lot['position'] = ('沙河主楼以北，西区篮球场与沙航中路之间。大爱广场旧址已划入学生公寓施工围挡，'
                       '搜索旧名会定位到这片工程用地。')
    lot['status'] = '工程用地 · 施工封闭范围'
    heading = '大爱广场旧址'
    notes = [p for p in lot.get('fieldNotes',[]) if p[0]!=heading]
    lot['fieldNotes'] = [[heading,
        '旧照片里的 I LOVE BUAA 装置由白色字母和一颗红心组成。学校通知自 2026 年 3 月 13 日起围挡施工，'
        '请勿按旧图前往打卡。尚未核实装置是否迁移。'],*notes]
