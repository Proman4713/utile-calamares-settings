#!/usr/bin/make -f

#SUBDIRS :=

all:
	# Desktop file
	(cd utile/po/ && make)
	# basicwallpaper
	(cd common/basicwallpaper && mkdir build && cd build && cmake .. -DCMAKE_BUILD_TYPE=Release && make)
	# OEM setup stuff
	(cd utile && mkdir oemconfig && cd oemconfig && mkdir -p usr/bin && mkdir -p etc/calamares && mkdir -p usr/share/xsessions && mkdir -p usr/libexec && mkdir -p etc && mkdir -p usr/share/applications && mkdir -p home/oem/Desktop)
	(cp utile/calamares-logs-helper utile/oemconfig/usr/bin/)
	(mkdir -p utile/oemconfig/etc/gdm && cp utile/oem/gdm.conf utile/oemconfig/etc/gdm/custom.conf)
	(cp utile/oem/sudoers.oem utile/oemconfig/etc/ && chmod 400 utile/oemconfig/etc/sudoers.oem)
	(cp utile/oem/calamares-oemfinish.sh utile/oemconfig/usr/libexec/)
	(cp utile/oem/calamares-finish-oem utile/oemconfig/usr/bin/)
	(cp utile/oem/calamares-finish-oem.desktop utile/oemconfig/usr/share/applications/)
	(cp -r utile/branding utile/oemconfig/etc/calamares/)
	(cp -r utile/oem/modules/ utile/oemconfig/etc/calamares/)
	(cp utile/oem/settings.conf utile/oemconfig/etc/calamares/)
	(cp utile/oem/utile-oem-env/utile-oem-environment.desktop utile/oemconfig/usr/share/xsessions/)
	(cp utile/oem/utile-oem-env/start-utile-oem-env utile/oemconfig/usr/libexec/)
	(cp common/basicwallpaper/build/basicwallpaper utile/oemconfig/usr/bin/)
	(cp utile/oem/calamares-finish-oem.desktop utile/oemconfig/home/oem/Desktop/)
	(fakeroot bash -c "chown -R root:root utile/oemconfig && tar cvzf utile/oemconfig.tar.gz utile/oemconfig")
	# Get rid of the unnecessary files
	find utile/ -type f -iname "*.in" | xargs rm -f
	find utile/ -type f -iname "Makefile" | xargs rm -f
	rm -rf utile/oemconfig
	rm -rf common/basicwallpaper/build
# vim:ts=4
