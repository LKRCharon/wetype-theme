package WetypeTheme;

use strict;
use warnings;
use Exporter qw(import);
use File::Basename qw(dirname);
use File::Spec;
use JSON::PP qw(decode_json);

our @EXPORT_OK = qw(load_theme load_svg_counts hex_rgb theme_names);
my $presets;

sub _load_presets {
    return $presets if $presets;
    my $path = File::Spec->catfile(dirname(__FILE__), '..', '..', 'references', 'theme-palettes.js');
    open my $fh, '<:raw', $path or die "$path: $!\n";
    local $/;
    my $source = <$fh>;
    close $fh or die "$path: close failed: $!\n";
    $source =~ s/\A\s*window\.WETYPE_THEME_PRESETS\s*=\s*//;
    $source =~ s/;\s*\z//;
    $presets = decode_json($source);
    die "$path: missing theme presets\n" unless ref($presets) eq 'HASH';
    return $presets;
}

sub theme_names {
    my $all = _load_presets();
    return sort grep { $_ ne 'svgCounts' && ref($all->{$_}) eq 'HASH' } keys %$all;
}

sub load_theme {
    my ($name) = @_;
    die "missing WeType theme name\n" unless defined $name && length $name;
    my $preset = _load_presets()->{$name};
    die "unknown WeType theme '$name'\n" unless ref($preset) eq 'HASH';
    $preset = _mac_profile($preset);
    _validate_theme($name, $preset);
    return $preset;
}

# Only the macOS adapter knows about instruction encoding and Apple resource roles.
sub _mac_profile {
    my ($t) = @_;
    my ($main,$accent,$dark,$light,$pale,$bright,$deep,$voice) =
        @$t{qw(primary accent darkAccent highlight paleBackground bright deep voiceStart)};
    hex_rgb($_) for ($main,$accent,$dark,$light,$pale,$bright,$deep,$voice);
    my $selected = $t->{candidateDark} // $dark;
    my $alt = $t->{candidateAlt} // $main;
    my $button = $t->{buttonStart} // $accent;
    my $end = $t->{buttonEnd} // $deep;
    my $appearance = $t->{appearance} // [$light,$bright,$main,$deep];
    my $phone = [$t->{phoneLight} // $light, @$appearance[1..3]];
    my @parts = unpack('v4', $main . chr(0));
    my @ops = (0xd2800000,0xf2a00000,0xf2c00000,0xf2e00000);
    my @menu = map { unpack('H*', pack('V',$ops[$_] | ($parts[$_] << 5))) } 0..3;
    my $red = $t->{voiceRed} // hex(substr($voice,1,2));
    die "unsupported voice start red channel\n" unless $red == 0 || $red == 255;
    return {
        label=>$t->{label}, description=>$t->{description},
        appearanceSelectedBackground=>$main, appearanceSelectedBackgroundDark=>$selected,
        appearanceSelectedForeground=>$t->{foreground} // '#FFFFFF',
        nativeMenuArm64=>\@menu, nativeCandidate=>$main, nativeAccent=>$accent,
        nativeVoiceAccentLight=>$t->{voiceLight} // $light, nativeVoiceAccent=>$t->{voiceAccent} // $accent,
        voiceGradient=>[$voice,$t->{voiceEnd} // $deep], voiceTopRed=>$red,
        buttonGradient=>[$button,$end], deviceGradientStart=>$t->{deviceStart} // $button,
        deviceGradientEnd=>$t->{deviceEnd} // $end, hotwordGradientStart=>$t->{hotword} // $light,
        devicePreviewStart=>$t->{deviceLight} // $light, phoneDownloadStart=>$t->{download} // $button,
        appearance=>$appearance, phonePreview=>$phone, toolbarPreview=>$phone,
        settingsLight=>$light, settingsAccent=>$accent, settingsAccentDark=>$dark,
        settingsButton=>$t->{button} // $button, paleBackground=>$pale,
        namedColors=>{candidate=>$main,candidateAlt=>$alt,candidateDark=>$selected,background=>$pale,accent=>$accent},
        svgMap=>{'#2AE59F'=>$light,'#23C891'=>$accent,'#00B176'=>$main,
                 '#1AC785'=>$t->{svgBright} // $bright,'#16AC66'=>$alt},
        connectIcon=>$t->{icon} // ($t->{candidateAlt} // $accent),
    };
}

sub _validate_theme {
    my ($name, $theme) = @_;
    for my $field (qw(nativeCandidate nativeAccent appearanceSelectedBackground appearanceSelectedForeground)) {
        hex_rgb($theme->{$field});
    }
    die "$name: appearanceSelectedBackground must match nativeCandidate\n"
        unless $theme->{appearanceSelectedBackground} eq $theme->{nativeCandidate};
    die "$name: selected preview text contrast must be at least 3:1\n"
        unless _contrast_ratio(
            $theme->{appearanceSelectedForeground},
            $theme->{appearanceSelectedBackground},
        ) >= 3;
    die "$name: settingsAccent must match nativeAccent\n"
        unless $theme->{settingsAccent} eq $theme->{nativeAccent};
    hex_rgb($theme->{settingsAccentDark});
    hex_rgb($theme->{appearanceSelectedBackgroundDark});
    unless ($name =~ /\A(?:macBlue|rosePink|wechatGreen)\z/) {
        for my $bg ($theme->{appearanceSelectedBackground}, $theme->{appearanceSelectedBackgroundDark}) {
            die "$name: insufficient candidate contrast\n"
                unless _contrast_ratio('#FFFFFF', $bg) >= 4.5 && _contrast_ratio('#151515', $bg) >= 3;
        }
    }
    hex_rgb($theme->{namedColors}{candidateAlt});
    hex_rgb($theme->{paleBackground});
    for my $field (qw(appearance phonePreview toolbarPreview)) {
        die "$name: $field must contain four color stops\n"
            unless ref($theme->{$field}) eq 'ARRAY' && @{ $theme->{$field} } == 4;
        hex_rgb($_) for @{ $theme->{$field} };
    }
    for my $field (qw(voiceGradient buttonGradient)) {
        die "$name: $field must contain two color stops\n"
            unless ref($theme->{$field}) eq 'ARRAY' && @{ $theme->{$field} } == 2;
        hex_rgb($_) for @{ $theme->{$field} };
    }
}

sub load_svg_counts {
    my ($build) = @_;
    my $counts = _load_presets()->{svgCounts}{$build};
    die "no SVG count profile for build '$build'\n" unless ref($counts) eq 'HASH';
    return $counts;
}

sub hex_rgb {
    my ($hex) = @_;
    die "invalid RGB color: " . (defined $hex ? $hex : '<undefined>') . "\n"
        unless defined $hex && $hex =~ /\A#[0-9A-Fa-f]{6}\z/;
    return [ map { hex($_) } ($hex =~ /\A#(..)(..)(..)\z/) ];
}

sub _contrast_ratio {
    my ($foreground, $background) = @_;
    my $fg = _relative_luminance($foreground);
    my $bg = _relative_luminance($background);
    my ($lighter, $darker) = $fg > $bg ? ($fg, $bg) : ($bg, $fg);
    return ($lighter + 0.05) / ($darker + 0.05);
}

sub _relative_luminance {
    my ($hex) = @_;
    my $rgb = hex_rgb($hex);
    my @linear = map {
        my $channel = $_ / 255;
        $channel <= 0.04045 ? $channel / 12.92 : (($channel + 0.055) / 1.055) ** 2.4;
    } @$rgb;
    return 0.2126 * $linear[0] + 0.7152 * $linear[1] + 0.0722 * $linear[2];
}

1;
