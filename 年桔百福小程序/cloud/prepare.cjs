// 微信云函数独立部署时，把同版审核与画布源文件复制进函数包。
const {copyFileSync}=require('node:fs')
const {join}=require('node:path')
for(const name of ['server/wechat.cjs','app/paint.js']){
 copyFileSync(join(__dirname,'..',name),join(__dirname,'functions/baifu',name.split('/')[1]))
}
