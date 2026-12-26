# Maintainer: Maxime Gauduin <alucryd@archlinux.org>
# Maintainer: Peter Jung <ptr1337@archlinux.org>
# Contributor: soloturn <soloturn@gmail.com>
# Contributor: Mark Wagie <mark.wagie@proton.me>

pkgname=cosmic-comp-plus
pkgver=1.12.0
pkgrel=3.45
epoch=1
pkgdesc='COSMIC compositor with patches for displays, input and window management'
arch=(x86_64)
url='https://github.com/AngelSherry/cosmic-comp-plus'
license=(GPL-3.0-only)
groups=(cosmic)
depends=(
  fontconfig
  libgcc
  glibc
  libdisplay-info
  libseat.so
  'libinput>=1.30'
  libxcb
  libxkbcommon
  mesa
  pixman
  procps-ng
  python
  systemd-libs
  wayland
)
provides=(cosmic-comp cosmic-comp-vrr-fix)
conflicts=(cosmic-comp cosmic-comp-vrr-fix)
# Only supersede releases published by this project, not the unrelated AUR builds.
replaces=(
  'cosmic-comp-vrr-fix=1:1.12.0-3.39'
  'cosmic-comp-vrr-fix=1:1.12.0-3.43'
  'cosmic-comp-vrr-fix=1:1.12.0-3.44'
)
optdepends=('python-gobject: optional Steam overlay idle guard')
makedepends=(
  patch
  just
  cargo
  git
  lld
)
# Reviewed upstream stable tag plus maintained local overlays.
source=('cosmic-comp::git+https://github.com/pop-os/cosmic-comp.git#commit=0681eaf68324d2afd8cac175d1e10a22b7d34cdf')
b2sums=('SKIP')


# BEGIN AUR XWayland baseline
source+=('normalize-active-output-origin.patch')
b2sums+=('ecc0b32de729270db8e20f61672aaa3b2b23c667297ce99c99165a886f948405e42f3d6f082973aa09928ae6676f60cc8d726824e071b15772a7c41f633e289a')
source+=('xwayland-pointer-warp-scale-1.8.patch')
b2sums+=('025ae4db5c3604bd25f3e5ddfcf442dee32fe6ba1b51d5301789705c6f11ec63b1a32170d17d51b352df26073287cccd464740d027e233d4e91dcd1ef3bb7dfa')
source+=('pointer-lock-region-lifecycle.patch')
b2sums+=('e94671f64610fc05512a479f0fa6750aef68569c6a6a1bba5ef049f18650f44e022728e9d9da14ed1651b1c5377d1b1cc36b01894cb7b3cd1211d05d32839c0e')
source+=('pointer-absolute-lock-guard-1.11.patch')
b2sums+=('489f8ba9d7d1f9c9e323f3d16930d8712ed40ceb0526c55453818014f45c63baee935c4ef3ac194b3dcb040ba66d3392c7302d09569cb289d7e6db5b64a93481')
source+=('xdg-popup-grab-lifecycle-1.8.patch')
b2sums+=('2ea1928b90dae5102a263a4910bf0729423ca0d1c29f2fb618ea60ea6011700c33986c1c148cd16a4346d790028612ff721cabed08833aa7758c56586ece0be4')
source+=('drm-node-update-lock-order.patch')
b2sums+=('9176632ffeedccd4fbfdb314080c4baff9d9067bb842911945a684a661885f87cb0abbb5fd8280112b6437bf761802579042d650dcac0260e2645b58ee45f647')
source+=('vrr-min-refresh-range.patch')
b2sums+=('87513dc86c6954e5f3ba442afbc9b4be302ed452695e29487d3ef908a4b4b1aae693cda08a7797423bc4d1d3417137908da3e6686e5a53d2b1fd641f222c6e77')
source+=('window-menu-access-1.9-1.11.patch')
b2sums+=('dd6f949d6926678dfdd73aac6bb7d1bedfc33943831c5a8f135d59ac0241002df98a7f3aed5ea5098e65d555d33c244b7ecb002da21146624b047b61a2c2a4e3')
source+=('retired-output-presentation-feedback.patch')
b2sums+=('bb019383b37741cdccf2e05e0226dd86582209fdda4684eaadf86b516e03a014aa949f5828523595101b2d7e7cb1e54b7497684bde1fd4f24a4e87317a46f5ba')
source+=('native-glow-transfer-damage.patch')
b2sums+=('6fe51e77ca58ca0f0ed9e7d178a068cc611a0205b58ed70de1b28447eaea49a5cf78a8a6c6aceb50ac304658c0118f5b9af03eae96ab356752d8c2aa13e799ac')
source+=('kms-stream-publish-complete-frame.patch')
b2sums+=('1cab6e283338132c8dc1a74824deb4e12171abaa3388906e0e2ed8843c060557fc9d244139dac58c166d623c3361e9616edb2de3ee9e9517ba7b4ba754a27c09')
source+=('blur-texture-state.patch')
b2sums+=('a26780a4f041826360c70b6b05948a14627f1fbc0672084c167092e24bbb531cb64f33e509cd045a1dd5497b03cb0a114925cd2f38394c885206c0e101e26224')
source+=('blur-scratch-cache.patch')
b2sums+=('1e1cf9ed48c9af5db314c7638f133ea4697426e5bd93e5d8cbbff219dedb2b49fbbecce00eba5027156b424fc994d880db44dafb853ff08572a8870e8217bd54')
source+=('workspace-capture-render-node.patch')
b2sums+=('4ddb52b580a06e9a828d02951fa47f35ce7a93ba2e4921b472aa11d7ca7365024384652ff119fc89d10eb1beeaba8365b37b515c361e5e10035924d9d90054f0')
source+=('background-render-node.patch')
b2sums+=('c8e4ba7b4ea69ed82f5aef45963bc0c94f20d5788963111e9f239a9ec2b67210c36be35220e2da6aad9e1b9556b0bc5d9d105fefc79e1221458e1cb06586b2bc')
source+=('panel-source-render-node.patch')
b2sums+=('e1ca9ce39c3fffd07f4eb6828ff717ad92b43a10176603a72d092b373d11d6f408b5658c7880c34dd077388bdc27053f654da22e6351d7c9ff7a041f29b066f9')
source+=('touch-cursor-modality-1.11.patch')
b2sums+=('7e504cb354ce098870a79f6f49ad3dbd5b8bd68605df491796678762e31c50ffbf5ac9d7059b7d4d253332437946286431e1428b105310d99fb6c8a2a32f93c1')
source+=('touch-contact-feedback.patch')
b2sums+=('4a8947a057ecffebdbaf88fd281421c7db7b08064c43f6fc838be46b679d5159184d093cff318876bd9783a8ec5c18cc95122a082b87177cb25fd39d6cba0e12')
source+=('nvidia-cross-device-export-guard.patch')
b2sums+=('ad503707df115d76f8cb27e0849797aaa13c58965edabe644491b25624c4bb5e9f5c8fb9c72826d55f9ad540ac74a9bc8be3ef28b502a61535072011b6e211b4')
source+=('nvidia-client-sampling-guard.patch')
b2sums+=('1f908ea00a645f51c93076e4c907f95959bf0dcf1210426380b757d6f54e3c3cda1adbf40020af2a1224177d421a7c88afa88ed3288e7baa7275474f0e82a085')
source+=('dmabuf-import-diagnostics.patch')
b2sums+=('88624fdc5ea83c7e44fc5835d650c08659f80703ea4c1f123b2e08458d47c2a4ae4d0dd75b90a8fbbf2e3533f91fdf28572d31901c147f4f6cfe0f5433590679')
source+=('nvidia-scanout-feedback-guard.patch')
b2sums+=('42a008861f7ee13d42d2b3b6797e97919c66a77b32dcc410c5c2f93bebc33879556dfdd314c41a94393f77739a64d82d8e5662901c12be28af307d251842473d')
source+=('output-transfer-diagnostics.patch')
b2sums+=('10c2caa5db9130716a5cf72d5cba48369de5d71556d4764f6648fe68255c2f327baae2312a563a6f35a33ac94085505d1d6687b1d36912904e72383e0e49c701')
source+=('toplevel-late-output-binding.patch')
b2sums+=('3eadbca96891a4bcf200f836bd4defc65cffcd4cc9b73bddd37b247134c1ab8c05361719c29449daabb375983ae9ecf2411e6c6df0dbf6c5f58bc0a8d26d950f')
source+=('image-copy-session-teardown.patch')
b2sums+=('7f5c9124beabbcfd5af245a54dfde1384d576a09fc3a567571129a8e6c331fc316bcb7ddb3a3e7cd4c0c4649a38aec3796b8b889bf24f4040493dc9bc4070c99')
source+=('custom-accel-1.12.patch')
b2sums+=('8d35720b75db7e2422f4a76cb5cde46c296dcd782d80d536c02544abafe5c90dc8992b9151aa6aa90a6c87eef6bb070febf4788c2ce34d0a9e6ec097c6f4fd0a')
source+=('xwayland-standard-cursor-size-1.11-1.12.patch')
b2sums+=('7d7e2a08b555afc838b8040a12044578e20cb152f6e75b759b0b698dca9637141f46b3603cdcf31f3d343646c04535423784ef28e62f84bdacac9272cbf1e9ae')
source+=('cursor-theme-live-sync-1.11-1.12.patch')
b2sums+=('5f57e98f835b93a85fcfccb94b6f807477f35742d31edd89668a8a9fb000c28819ccc7b659d0cfd2ab79331bc884692163e8d96a2e5a793d2473e04fe10f5ad9')
source+=('codex-pet-focus-outline-1.12.patch')
b2sums+=('60c3b187b4c66df16d69d6edb22856d0d6cd59de3d4ec662274edbdb70274a0c20b23e3c40d2f1b32a86b3550299454be228a3b5024ce34c20a212958d44d483')
source+=('codex-pet-border-shadow-1.12.patch')
b2sums+=('8211d14d8ae1a377f89994cd1a4d5d9be3be422f468365c72ab86ff3982b56ff44bfde45df031ad9bc871fb9e00b1f813f012b9d071ad1b1eb5a6de620986950')
source+=('xwayland-workarea-1.12.patch')
b2sums+=('f475b6d873ab2c8b7530aa43931816820cd0ca3854200543247b79994d06a0551bc1f56a3e1c9d6038eadc183abc32833c2b6c8b531151b494e462aef1682022')
source+=('xwayland-managed-popup-1.12.patch')
b2sums+=('a08f07194279d0918ba24c9e60561477f8b6904d812c177eb1856ebef8025cfd1e0d537e6de565a567eeea7172480bca4bf775ad593dd0a713cf8d93a8051d7d')
source+=('xwayland-skip-taskbar-transients-1.12.patch')
b2sums+=('b00cbc4fe3f8ce85af3d905bbbbc6b75fa5a87ebf19997c76532b79578401748fa43d6f6b7839d33afabb2236c44ccdb6398e3bfef0d824f6966b8ba47e17238')
source+=('xwayland-menu-dismissal-1.12.patch')
b2sums+=('cf2eca7bf533cb42a7432d0afeb8447d272cb136310c95d166a66c36f5f464f058aa6a70b5f393912b33b99d6352a643f833b9f7088bb6efa87809febab383fd')
source+=('xwayland-menu-layers-1.12.patch')
b2sums+=('ccec5558e0e2e3e3f97be2e3acc5871010ccdbeb3baacf1c7d71f0010aabad8914c8d7b1764668386e21bd416628490d907bf8e82b5282c23a6d96ddc809c983')
source+=('xwayland-menu-first-paint-1.12.patch')
b2sums+=('656ad52e42a8c4455b29b241e7dad13d785531a11d7000a7954e46850e97d0be9e731b2247b2a613c606d000452ddf95e9cc5f0ac873e0c5ba0bdcc1f473c483')
source+=('xwayland-menu-split-paint-1.12.patch')
b2sums+=('baec16bd42fc144c032fb6d4cf97e3196840d34f936a8683fc959e5a6557d91df03d70462acaceb58f2bec3c68852e148b17abb8530dafff2c02676f7b73986b')
source+=('xwayland-menu-overlap-paint-1.12.patch')
b2sums+=('7467df2ef1ae23689e11749c2debac5e2314d0d2af367e1030d95f9a9d8c1b0b11c0757482e0fa87b84417fcb2d20e14e1d5ae1fb7690b5970c9903c046e774f')
source+=('lid-active-external-1.12.patch')
b2sums+=('9fad5bb9fb5ca4755b6a59ddb0b3b28da2fb7ec788528810d3f115ecd42625fd544c99cae3128b4686811b873f6c8d4cdd39756f2f3802aad887be008256c9bb')
source+=('smithay-popup-lifecycle-only.patch')
b2sums+=('966f64a19a55857c501ba3b90e962970abe055a9650f3d8c3b4b30248b6aca5b12be9c18e18c9817f4f647b7388024dac8c812adea1c92641f7ff4a623b8eb6c')
source+=('smithay-transfer-buffer-lifetime.patch')
b2sums+=('445b43a17d0fdd75d48be2f75b8d3f7a7b8d624899b6615590e6e758f2f775020a3cfe9c2a5df3023807e7f22983cdcd60808ad619be7fad46d32e586119161b')
source+=('smithay-native-draw-damage.patch')
b2sums+=('5f0fc75ae069bd40564a345406ad68650ddb6a951e03a3a5189205d54c343c44e00e58a8d36c16eee224502084f6570a15e41a7dec021658d747bfe0144baaf5')
source+=('smithay-backdrop-dependency-order.patch')
b2sums+=('962073a8f5327c3e9ec855424e652f1abe9989988fe687253c919b68a63020987f3530fa286e69649b457711395a0cd19c588d662d1cea071e15aaab9bd69b0e')
source+=('smithay-retained-surface-textures.patch')
b2sums+=('8c2166014f27cb5fa482779c545ca561e52aaf1597421968abe9cfea9098d825d2158a5e75f821b9724b688cfb53cf9b18bf8afd80d23c0c3c3865d2c04ffc57')
source+=('smithay-blit-read-buffer.patch')
b2sums+=('45c30616a64109d2499a3701269ae35ec3d8c3bf997c1dae5b553616edff206d1ac6a0348a87f58a1b6315a97006d2528a97c8b5f94839d65dce0c456da1018a')
source+=('smithay-backdrop-occlusion.patch')
b2sums+=('b707b03eaea1f2c99eb8cf3611415fbcff2d03b05fdb2c12ad6aba39bd37a5676fa86d8e9a43d4153502f718d8c46b53e8848919e6bea77ff8b29515ae3c1521')
source+=('smithay-shadow-copy-damage.patch')
b2sums+=('12305e1ded8dc8a6ae3a3edc120dbdc23f04bc998f88072b05ad93b906384ef503e40d77f616c6182c7bf79ef6b9e5dd9f99e9abe7a7bab99fc6187df34d76be')
source+=('smithay-shadow-read-lifetime.patch')
b2sums+=('05f889b44ada1b914f5103079f632464857dddf1341a4b29318ef12b4a085d73232d66ff01b086b26a36fc608dd35365b3874d92f09c2739c0eacb766effb361')
source+=('smithay-shadow-fence-fanout.patch')
b2sums+=('abba9901588366477e68479a8bb072245535ec09fd9e1c315ab9f1e16368372546af64ad319a4ccc49257613edc182bd4ea845de89b13f52c96b478ebdadf239')
source+=('smithay-memory-copy-layout.patch')
b2sums+=('87ab9b2f8496d6eda39b3178bfa930982f750fa547d1b80be52f7455c3e752e23f919a4f630d5c81a47b00c62ab509fec6d767ea95e2f151d3c8044763ac649c')
source+=('smithay-frame-copy-damage-union.patch')
b2sums+=('96e5180ad58e891e8e8cf22ff360bbac1acd7a0253b9d6077c91d5db14d555c9248977f30c0bb564b999d590be548fb495a6025122285927375761d20f2baceb')
source+=('smithay-transfer-diagnostics.patch')
b2sums+=('8084d89eeb7ff181a8b848bf8397dcdea91e869e79b9341adc174cd59a44f9f84747d524f50e2f345c629bbe29426a32336ad746ba6fad2edf2082f991afe001')
source+=('smithay-occluded-content-damage.patch')
b2sums+=('71d15f379a42b3b7d7b56183ac9126b394762865f74b211447fd6f82bebaadde5638fdd8a167baec497477343f329fce00afb2dc6ad6e2483a5bc86edfe86892')
source+=('smithay-xwm-workarea-1.12.patch')
b2sums+=('56c2807155423182d31ded58dacc4ba35dd5a0769e945179b2899767a275b90dd34f8ddd4ea36f86ef5aaa2ef947bd9d151d589625b7720451f587b2491b9764')
source+=('smithay-xwm-tray-menu-1.12.patch')
b2sums+=('7313287fe0a4fbc111e05967d208fd7f5801be445d5c7d8e02a715fb7850bffc1d341a7297fa80e1c839c6ea112982fa0558cf822a830c7fe163fe7111ff29b3')
source+=('prepare-popup-smithay.py')
b2sums+=('e8b21326fac8ca6fb106961464919621d27c42748a84eb75454de81dbf99eea5a6a46e67b8502c22e1ddb0156eedd3aed179b5f8a23dc1de5d6a585051f3f48f')
# END AUR XWayland baseline

# User tools are shipped in the package, never activated at install time.
source+=('cosmic-touchpad-curve.py' 'steam-overlay-idle-guard.py' 'steam-overlay-idle-guard.service')
b2sums+=(
  '7f48c9a517dc23790556726814f397b1565d681578d97fee6b768446adb26c8f2f0b0398e89e8096291f81f38877749921696e67a437cf7e9cf0a528f2c205c7'
  '0fbb6b752fead06fa3db80383ec487a0988b0230b55885eec51ee774cde0291ae5edf1cfb0d7d87eb48ead85512a96a84c624027ef3ef9f337abf878db6c28b7'
  'c09c56a73e1a7d1f8a2cf5d23b54cc04dcfc72c7116dc88b9f3cc3a64f099fed5f972bd140b5055af9ce3a6ad322bb27c3709e18f92aa0ea4c2a6214ca5daa16'
)

prepare() {
  cd cosmic-comp
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/normalize-active-output-origin.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-pointer-warp-scale-1.8.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/pointer-lock-region-lifecycle.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/pointer-absolute-lock-guard-1.11.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xdg-popup-grab-lifecycle-1.8.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/drm-node-update-lock-order.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/vrr-min-refresh-range.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/window-menu-access-1.9-1.11.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/retired-output-presentation-feedback.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/native-glow-transfer-damage.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/kms-stream-publish-complete-frame.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/blur-texture-state.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/blur-scratch-cache.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/workspace-capture-render-node.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/background-render-node.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/panel-source-render-node.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/touch-cursor-modality-1.11.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/touch-contact-feedback.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/nvidia-cross-device-export-guard.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/nvidia-client-sampling-guard.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/dmabuf-import-diagnostics.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/nvidia-scanout-feedback-guard.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/output-transfer-diagnostics.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/toplevel-late-output-binding.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/image-copy-session-teardown.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/custom-accel-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-standard-cursor-size-1.11-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/cursor-theme-live-sync-1.11-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/codex-pet-focus-outline-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/codex-pet-border-shadow-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-workarea-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-managed-popup-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-skip-taskbar-transients-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-menu-dismissal-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-menu-layers-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-menu-first-paint-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-menu-split-paint-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/xwayland-menu-overlap-paint-1.12.patch"
  patch --batch --fuzz=0 -Np1 -i "${srcdir}/lid-active-external-1.12.patch"

  cargo fetch --locked
  python3 "${srcdir}/prepare-popup-smithay.py" "$PWD" "${srcdir}/smithay-popup-lifecycle-only.patch" "${srcdir}/smithay-transfer-buffer-lifetime.patch" "${srcdir}/smithay-native-draw-damage.patch" "${srcdir}/smithay-backdrop-dependency-order.patch" "${srcdir}/smithay-retained-surface-textures.patch" "${srcdir}/smithay-blit-read-buffer.patch" "${srcdir}/smithay-backdrop-occlusion.patch" "${srcdir}/smithay-shadow-copy-damage.patch" "${srcdir}/smithay-shadow-read-lifetime.patch" "${srcdir}/smithay-shadow-fence-fanout.patch" "${srcdir}/smithay-memory-copy-layout.patch" "${srcdir}/smithay-frame-copy-damage-union.patch" "${srcdir}/smithay-transfer-diagnostics.patch" "${srcdir}/smithay-occluded-content-damage.patch"
  patch --batch --fuzz=0 -Np1 -d "${srcdir}/smithay-local" -i "${srcdir}/smithay-xwm-workarea-1.12.patch"
  patch --batch --fuzz=0 -Np1 -d "${srcdir}/smithay-local" -i "${srcdir}/smithay-xwm-tray-menu-1.12.patch"
  sed 's/lto = "fat"/lto = "thin"/' -i Cargo.toml
}

build() {
  cd cosmic-comp
  RUSTFLAGS+=" -C link-arg=-fuse-ld=lld"
  just build-release --frozen --features custom-accel
}

package() {
  cd cosmic-comp
  just --set rootdir "${pkgdir}" --set prefix /usr install
  install -Dm755 "${srcdir}/cosmic-touchpad-curve.py" "${pkgdir}/usr/bin/cosmic-touchpad-curve"
  install -Dm644 "${srcdir}/steam-overlay-idle-guard.py" "${pkgdir}/usr/lib/${pkgname}/steam-overlay-idle-guard.py"
  install -Dm644 "${srcdir}/steam-overlay-idle-guard.service" "${pkgdir}/usr/lib/systemd/user/steam-overlay-idle-guard.service"
}

# vim: ts=2 sw=2 et:
