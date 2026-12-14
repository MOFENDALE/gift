// 分包可读取主包。两个狮子图集各放一页，主包另含前两镜的场景与母女。
const shared = ['actor/lion0.png', 'film/river.png', 'film/bridge.png', 'people/tug.png']
module.exports = (name) => (shared.includes(name) ? '/runtime/' : '/winter/runtime/') + name
