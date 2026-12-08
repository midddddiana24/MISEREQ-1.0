<?php

$root = dirname(__DIR__);
$logos = [
    [
        'source' => $root.'/public/images/wvsu-janiuay-logo.png',
        'png' => $root.'/public/images/wvsu-janiuay-logo-108.png',
        'webp' => $root.'/public/images/wvsu-janiuay-logo-108.webp',
        'max_width' => 108,
        'max_height' => 108,
    ],
    [
        'source' => $root.'/public/images/Bagong_Pilipinas_logo.png',
        'png' => $root.'/public/images/bagong-pilipinas-logo-98.png',
        'webp' => $root.'/public/images/bagong-pilipinas-logo-98.webp',
        'max_width' => 98,
        'max_height' => 98,
    ],
];

foreach ($logos as $logo) {
    [$sourceWidth, $sourceHeight] = getimagesize($logo['source']);
    $scale = min($logo['max_width'] / $sourceWidth, $logo['max_height'] / $sourceHeight, 1);
    $targetWidth = max(1, (int) round($sourceWidth * $scale));
    $targetHeight = max(1, (int) round($sourceHeight * $scale));

    $source = imagecreatefrompng($logo['source']);
    $target = imagecreatetruecolor($targetWidth, $targetHeight);
    imagealphablending($target, false);
    imagesavealpha($target, true);
    $transparent = imagecolorallocatealpha($target, 0, 0, 0, 127);
    imagefilledrectangle($target, 0, 0, $targetWidth, $targetHeight, $transparent);

    imagecopyresampled(
        $target,
        $source,
        0,
        0,
        0,
        0,
        $targetWidth,
        $targetHeight,
        $sourceWidth,
        $sourceHeight
    );

    imagepng($target, $logo['png'], 9);
    imagewebp($target, $logo['webp'], 88);
    $pngCheck = imagecreatefrompng($logo['png']);
    $webpCheck = imagecreatefromwebp($logo['webp']);
    $pngCornerAlpha = (imagecolorat($pngCheck, 0, 0) >> 24) & 0x7F;
    $webpCornerAlpha = (imagecolorat($webpCheck, 0, 0) >> 24) & 0x7F;

    printf(
        "%s %dx%d %d bytes -> %dx%d PNG %d bytes, WebP %d bytes, transparency PNG=%s WebP=%s%s",
        basename($logo['source']),
        $sourceWidth,
        $sourceHeight,
        filesize($logo['source']),
        $targetWidth,
        $targetHeight,
        filesize($logo['png']),
        filesize($logo['webp']),
        $pngCornerAlpha > 0 ? 'yes' : 'no',
        $webpCornerAlpha > 0 ? 'yes' : 'no',
        PHP_EOL
    );

    imagedestroy($webpCheck);
    imagedestroy($pngCheck);
    imagedestroy($target);
    imagedestroy($source);
}
