<?php

// Create a print-resolution derivative; retain the original university artwork.
$source = imagecreatefrompng(__DIR__.'/../public/images/wvsu-logo.png');
if ($source === false) {
    throw new RuntimeException('Could not load the university logo.');
}
$size = 240; // Four source pixels per displayed pixel in the 60px PDF header.
$target = imagecreatetruecolor($size, $size);
imagealphablending($target, false);
imagesavealpha($target, true);
imagefill($target, 0, 0, imagecolorallocatealpha($target, 255, 255, 255, 127));
imagecopyresampled($target, $source, 0, 0, 0, 0, $size, $size, imagesx($source), imagesy($source));
if (! imagepng($target, __DIR__.'/../public/images/wvsu-logo-pdf.png', 9)) {
    throw new RuntimeException('Could not write the PDF logo.');
}
echo "Created the 240px PDF logo.\n";
