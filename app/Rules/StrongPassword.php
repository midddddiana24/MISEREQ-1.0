<?php

namespace App\Rules;

use Closure;
use Illuminate\Contracts\Validation\ValidationRule;
use Illuminate\Translation\PotentiallyTranslatedString;

class StrongPassword implements ValidationRule
{
    /** Requirements shared by server validation and registration feedback. */
    public static function requirements(): array
    {
        $minimum = (int) config('security.password.min_length', 8);

        return [
            ['id' => 'length', 'minimum' => $minimum, 'label' => "At least {$minimum} characters", 'message' => "The :attribute must be at least {$minimum} characters long."],
            ['id' => 'uppercase', 'pattern' => '[A-Z]', 'label' => 'One uppercase letter (A–Z)', 'message' => 'The :attribute must contain at least one uppercase letter.'],
            ['id' => 'lowercase', 'pattern' => '[a-z]', 'label' => 'One lowercase letter (a–z)', 'message' => 'The :attribute must contain at least one lowercase letter.'],
            ['id' => 'number', 'pattern' => '[0-9]', 'label' => 'One number (0–9)', 'message' => 'The :attribute must contain at least one number.'],
            // All ASCII punctuation, matching the existing allowed special characters.
            ['id' => 'symbol', 'pattern' => '[\\x21-\\x2F\\x3A-\\x40\\x5B-\\x60\\x7B-\\x7E]', 'label' => 'One special character (e.g. ! @ #)', 'message' => 'The :attribute must contain at least one special character (!@#$%^&*...).'],
            ['id' => 'repetition', 'pattern' => '(.)\\1{2,}', 'invert' => true, 'label' => 'No three identical characters in a row', 'message' => 'The :attribute cannot contain more than 2 consecutive identical characters.'],
        ];
    }

    /**
     * Run the validation rule.
     *
     * @param  Closure(string): PotentiallyTranslatedString  $fail
     */
    public function validate(string $attribute, mixed $value, Closure $fail): void
    {
        if (! is_string($value)) {
            $fail('The :attribute must be a string.');

            return;
        }

        foreach (self::requirements() as $requirement) {
            $matches = isset($requirement['minimum'])
                ? mb_strlen($value, 'UTF-8') >= $requirement['minimum']
                : preg_match('~'.$requirement['pattern'].'~u', $value) === 1;
            if ($requirement['invert'] ?? false) {
                $matches = ! $matches;
            }
            if (! $matches) {
                $fail($requirement['message']);

                return;
            }
        }
    }
}
