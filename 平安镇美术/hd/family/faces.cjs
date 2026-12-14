// Portrait board · eyes, brows and mouths painted separately from the shared silhouettes.
const { study } = require('./draw.cjs')
const { board } = require('./sheet.cjs')
const moods = [
  ['自然', '母亲 · 平视桥面'],
  ['微笑', '母亲 · 听见女儿'],
  ['开心', '女孩 · 笑出声'],
  ['惊讶', '女孩 · 球滚过来'],
  ['期待', '女孩 · 等它扑出去'],
  ['好奇', '女孩 · 歪头追看'],
  ['担心', '母亲 · 脚下打滑'],
  ['思念', '母亲 · 遥望渡头'],
  ['欣慰', '外婆 · 总算回来了'],
  ['感动', '外婆 · 含着泪笑'],
  ['放松', '母亲 · 松了口气'],
  ['困倦', '女孩 · 强撑着等'],
]
function portrait(ctx, id) {
  study(
    ctx,
    ({
      c,
      at,
      p,
      l,
      dot,
      grad,
      wash,
      clip,
      plum,
      bead,
      collar,
      motherHead,
      childHead,
      grannyHead,
      ink,
      hair,
      skin,
      gold,
      sun,
      ice,
    }) => {
      const little = [3, 4, 5, 6, 12].includes(id),
        elder = id === 9 || id === 10
      const turn = [0, 0, 13, -13, 2, -16, 24, 9, -6, 13, 1, 18, 20][id]
      const dark = elder ? '#502e3b' : '#341728',
        crease = '#b85239'
      // Every pair has a separate lid contour. Far-side width changes with the turn of the face.
      function eye(x, y, size, far) {
        at(x, y, far ? 2 : -3, size, () => {
          if (far) c.scale(elder ? 0.64 : 0.56, 0.93)
          let lid,
            lower,
            brow,
            gx = 5,
            gy = 1,
            r = 13
          switch (id) {
            case 1:
              lid = 'M-23 1Q-6-20 12-11Q21-7 21 0'
              lower = 'Q11 17-9 11Q-18 8-23 1'
              brow = 'M-28-19Q-13-29 15-23'
              break
            case 2:
              lid = 'M-24 0Q-5-18 12-9Q20-5 21 1'
              lower = 'Q1 14-18 6Z'
              brow = 'M-28-17Q-9-30 15-22'
              gx = 6
              gy = 5
              break
            case 3:
              lid = 'M-23 3Q-5-20 21 0'
              brow = 'M-26-16Q-6-34 14-21'
              break
            case 4:
              lid = 'M-22 3C-23-25 16-29 21-3L21 4'
              lower = 'Q16 20-3 18Q-21 17-22 3'
              brow = 'M-22-21Q-6-39 15-27'
              gx = 4
              gy = 2
              r = 11
              break
            case 5:
              lid = 'M-24 4C-22-15-8-22 9-17Q22-14 22 4'
              lower = 'Q17 18-3 17Q-19 16-24 4Z'
              brow = 'M-23-22Q-2-34 14-26'
              gx = 5
              gy = -3
              r = 16
              break
            case 6:
              lid = far ? 'M-22 2Q-1-19 22 1' : 'M-23 0Q-15-18 5-16Q20-15 21 1'
              lower = 'Q14 17-6 14Q-20 11-23 0Z'
              brow = far ? 'M-18-24Q6-18 14-18' : 'M-24-21Q-11-35 15-24'
              gx = 8
              gy = -4
              break
            case 7:
              lid = 'M-21 4Q-1-2 11-12Q20-10 22 1'
              lower = 'Q16 16-8 13Q-19 11-21 4Z'
              brow = far ? 'M-22-22Q-12-11 17-14' : 'M-27-12Q-4-11 12-25'
              gx = 6
              gy = 5
              r = 11
              break
            case 8:
              lid = 'M-23-1Q-6-2 10-10Q21-10 22 0'
              lower = 'Q7 14-12 8L-19 5Z'
              brow = far ? 'M-19-26L14-20' : 'M-27-16Q-6-18 13-26'
              gx = 9
              gy = -1
              r = 12
              break
            case 9:
              lid = 'M-23 2Q-2-14 21 0'
              brow = 'M-29-19Q-11-37 15-25'
              break
            case 10:
              lid = 'M-23 1Q-6-6 9-10Q20-11 22 0'
              lower = 'Q12 15-8 10L-20 6Z'
              brow = far ? 'M-22-30L16-19' : 'M-30-15Q-3-18 13-29'
              gx = 6
              gy = 3
              r = 12
              break
            case 11:
              lid = 'M-22-1Q-6 10 20-1'
              brow = 'M-24-19Q-8-26 12-22'
              break
            case 12:
              lid = far ? 'M-21 1Q0 8 19 1' : 'M-23-1Q-8 2 20-3'
              lower = far ? null : 'Q4 16-13 8Z'
              brow = far ? 'M-21-22L17-16' : 'M-25-13Q-1-16 13-23'
              gx = 2
              gy = 2
              break
          }
          if (lower) {
            const d = lid + lower
            p('#fff6d7', d)
            clip(d, () => {
              dot(gx, gy, r, r * 1.23, dark)
              dot(gx, gy + 1, r - 2, r * 1.15, grad(gx, -8, gx, 17, '#28142a', '#7c3423', '#e78124'))
              dot(gx + 1, gy - 2, r * 0.6, r * 0.8, '#281728')
              dot(gx + 4, gy - 6, 3.3, 3.5, '#fff9e5')
              dot(gx - 5, gy - 2, 1.65, 1.5, '#fffbb8')
              if (id === 5) {
                dot(gx - 5, gy + 9, 3.8, 2.8, '#ffdc6f')
                dot(gx + 6, gy + 7, 2, 3, '#ffc681')
                p('#fff6c1', 'M3-14L5-10L9-9L5-8L4-4L2-8L-1-9L2-10Z')
              }
            })
          }
          l(dark, 3.3, lid)
          l(dark, 1.7, 'M-21 2L-27-2M-18-1L-22-5')
          if (!lower || id === 8 || id === 12) l('#c46743', 1.6, 'M-13-8Q-1-11 11-10')
          if (id === 3 || id === 9 || id === 10) {
            l(crease, 1.5, 'M-16 7Q-10 13 1 12M-25 7L-30 10')
            wash(-10, 16, 20, 10, '#fa695396')
          }
          if (id === 4 || id === 5) l('#ab513b', 1.45, 'M-13 16Q-5 20 4 18')
          if (id === 7 || id === 8) l('#b85d3d', 1.4, 'M-13 12Q-6 15 1 14')
          if (elder) {
            l('#ac503c', 1.7, 'M-24 1L-31-3M-24 5L-31 6M-19 13Q-10 22 3 18')
            l('#685261', 5.8, brow)
            c.translate(0, -1.2)
            l('#b4a1a1', 1.4, brow)
          } else l('#482231', 3.1, brow)
          if (id === 10) {
            p('#bee1e6', 'M-22 4Q-12 8-2 9L18 6Q3 13-12 11L-18 14Z')
            l('#fffcea', 1.6, 'M-17 8Q-8 11 1 10')
            if (!far) {
              p('#ebc5a7', 'M-17 11Q-17 20-21 29C-23 34-12 36-15 27Q-16 20-13 11Z', '#cf936e', 0.8)
              l('#fffdec', 1.9, 'M-17 12L-19 24M-18 29L-18 30')
            }
          }
        })
      }
      function features() {
        if (little) {
          eye(162, 99, 0.78, true)
          eye(111, 103, 0.96, false)
        } else if (elder) {
          eye(291, 176, 1.26, true)
          eye(214, 183, 1.46, false)
        } else {
          eye(182, 119, 0.73, true)
          eye(133, 120, 0.87, false)
        }
        if (elder) {
          l(
            '#c16b51',
            2.1,
            'M182 125Q204 118 244 124M202 132L228 133M217 224Q184 225 183 251M283 227Q298 233 298 247',
          )
          p('#dc7651', 'M249 212Q262 203 279 217L292 216Q284 228 261 224L253 220Z')
          l('#aa493f', 2.6, 'M255 222Q250 219 253 215M264 224L269 223M277 223L286 220')
          l('#fff1bd', 4, 'M269 209L282 214')
          if (id === 9) {
            p('#b54038', 'M204 244Q238 265 284 239Q257 278 222 263Z')
            l('#7b2934', 3, 'M204 244Q239 269 284 239')
            l('#ffeeae', 3, 'M230 274L256 275')
          } else {
            p('#882933', 'M205 248Q225 254 250 249Q272 242 287 242Q270 277 245 274Q221 271 205 248')
            p('#f6805f', 'M230 265Q248 256 265 264Q249 280 230 265')
            p('#fff0c5', 'M211 249Q243 253 281 242L276 251Q247 263 219 255Z')
            l('#aa4e3a', 2.7, 'M226 281Q241 286 254 282')
          }
          l('#b45543', 2.4, 'M181 229L185 224M191 231L197 225M200 244L209 241M282 237L287 240')
          return
        }
        if (little) {
          l('#cf523c', 1.6, 'M88 128L92 124M94 129L98 125M100 129L103 126M165 128L168 125')
          p('#ce553d', 'M145 119Q153 117 154 121Q149 123 145 119')
          dot(151, 117, 3, 1.6, '#fff2bd')
        } else {
          l('#c45f3c', 1.5, 'M111 145L115 141M117 146L121 142M123 147L126 144')
          p('#d76845', 'M174 146L184 145L184 148L179 150L175 149')
          l('#913633', 1.62, 'M179 149L182 149')
        }
        switch (id) {
          case 1:
            l('#89353a', 2.3, 'M154 164Q163 163 168 164L179 163')
            l('#ffeab7', 2.4, 'M160 169L173 170')
            break
          case 2:
            p('#b3383b', 'M144 158Q160 166 183 160Q169 178 144 158')
            l('#7a2731', 2, 'M144 158Q160 168 182 160')
            l('#fff6bd', 2, 'M161 171L171 172')
            break
          case 3:
            p('#842136', 'M112 129Q136 136 160 126Q157 158 140 158Q122 158 112 129', '#691a31', 1.8)
            p('#ff8767', 'M124 149Q136 139 153 151Q135 165 124 149')
            p('#fff8d9', 'M115 130Q139 135 158 128L156 136Q136 144 118 137Z')
            break
          case 4:
            dot(142, 142, 8.9, 11.3, '#862439', -0.21, '#a94537', 2)
            dot(142, 148, 5.7, 3.9, '#f27963')
            l('#ffeaba', 1.9, 'M139 156L146 156')
            break
          case 5:
            p('#9e2933', 'M124 134Q141 136 154 129Q150 147 139 147Q130 146 124 134')
            p('#ff8565', 'M133 143Q138 139 148 141Q141 149 133 143')
            l('#fff9d5', 2.3, 'M130 135Q140 136 150 133')
            break
          case 6:
            p('#93243b', 'M137 137Q144 131 156 135Q151 144 137 137')
            l('#fff0bc', 1.7, 'M144 142L151 143')
            break
          case 7:
            p('#913538', 'M147 170Q165 151 180 166Q180 171 174 171Q161 167 147 170')
            l('#ffdfaa', 2.8, 'M156 166Q167 161 176 166')
            break
          case 8:
            l('#903133', 2.3, 'M149 161Q159 167 173 163L179 163')
            l('#ffeead', 2, 'M161 169L171 169')
            break
          case 11:
            p('#b1403d', 'M152 162Q166 166 179 161Q172 174 162 171Q155 170 152 162')
            l('#ffb476', 2, 'M159 165L174 165')
            break
          case 12:
            dot(141, 144, 13.4, 14.5, '#772035', 0, '#ac4439', 1.5)
            dot(140, 151, 9, 6, '#ee6b61')
            break
        }
      }
      // Outfits stay on the shoulder line while the head tilts around the neck.
      if (little) {
        p('#ac2730', 'M27 252Q54 172 131 167Q235 158 273 246Z', ink, 3)
        p('#cb7052', 'M111 114L188 118L195 202L118 205Z', ink, 3)
        at(155, 211, -7, 0.88, () => collar(true))
        at(156, 189, turn, 1.11, () => {
          c.translate(-88, -158)
          childHead(features)
        })
      } else if (elder) {
        p('#932944', 'M-11 251Q12 151 106 143L242 201L286 249Z', ink, 3)
        p('#c67554', 'M95 130L191 182V220L101 190Z', ink, 3)
        l('#441c38', 13, 'M92 173Q149 231 206 221L211 202')
        l(gold, 2.4, 'M95 175Q160 234 208 223L213 208')
        at(135, 195, turn, 0.65, () => {
          c.translate(-143, -310)
          grannyHead(features)
        })
      } else {
        p('#145755', 'M18 240Q44 166 99 157L206 183Q256 190 274 240Z', ink, 3)
        p('#ce6a4c', 'M113 132L184 147L198 204L106 191Z', ink, 2.8)
        at(147, 213, 0, 1, () => collar())
        at(146, 198, turn, 0.98, () => {
          c.translate(-112, -208)
          motherHead(features)
        })
      }
      if (id === 5 || id === 12) {
        // A fist tucked at the chin, or a palm rubbing a sleepy eye.
        at(id === 5 ? 194 : 210, id === 5 ? 223 : 184, id === 5 ? -12 : 17, 0.96, () => {
          p('#c4292c', 'M-32 12Q-2 0 20 19L37 84H-43Z', ink, 3)
          l('#ffdb98', 12, 'M-27 11Q-8 0 18 14')
          if (id === 12) {
            p(
              skin,
              'M-17 9Q-30-5-27-18L-24-31Q-21-35-18-29Q-12-42-8-34Q-3-41 1-34Q7-36 9-27L12-12L18-17Q23-20 24-13Q18 2 14 12Q0 7-17 9Z',
              '#812a36',
              2,
            )
            l('#c26946', 1.6, 'M-18-29L-17-14M-8-34L-7-15M1-34L3-16M12-12L11-4')
          } else {
            p(
              skin,
              'M-21 6L-30-8Q-34-17-27-20Q-27-26-19-25Q-14-31-7-27Q1-31 11-22L18-13L16 11Z',
              '#792335',
              2.1,
            )
            l('#bd573b', 1.8, 'M-27-20L-15-10M-19-25L-7-16M-7-27L2-19M15-14Q2-19-8-11Q-11-4 2-5L8-1')
          }
        })
      }
    },
  )
}
board(
  'expressions',
  '三代人的十二个表情',
  moods,
  portrait,
  '表情试稿   /   每种情绪先选一位角色试演，未扩成三人各十二式。',
)
